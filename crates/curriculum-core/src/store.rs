use std::fs;
use std::path::Path;

use rusqlite::{params, Connection};
use thiserror::Error;

use crate::models::{
    CurriculumDoc, LabManifest, McqItem, McqProgress, SymbolSpec, UserNote,
};

#[derive(Debug, Error)]
pub enum StoreError {
    #[error("SQLite error: {0}")]
    Sqlite(#[from] rusqlite::Error),
    #[error("IO error: {0}")]
    Io(#[from] std::io::Error),
    #[error("JSON parse error: {0}")]
    Json(#[from] serde_json::Error),
}

/// Offline SQLite store for curriculum, MCQs, user notes/bookmarks, and self-assessment scores.
///
/// NOTE: By design, NO level or module is ever locked or gated behind quiz completion.
pub struct CurriculumStore {
    conn: Connection,
}

impl CurriculumStore {
    pub fn open_in_memory() -> Result<Self, StoreError> {
        let conn = Connection::open_in_memory()?;
        let store = Self { conn };
        store.init_schema()?;
        Ok(store)
    }

    pub fn open_file(path: impl AsRef<Path>) -> Result<Self, StoreError> {
        if let Some(parent) = path.as_ref().parent() {
            fs::create_dir_all(parent)?;
        }
        let conn = Connection::open(path)?;
        let store = Self { conn };
        store.init_schema()?;
        Ok(store)
    }

    fn init_schema(&self) -> Result<(), StoreError> {
        self.conn.execute_batch(
            r#"
            CREATE TABLE IF NOT EXISTS modules (
                id TEXT PRIMARY KEY,
                level INTEGER NOT NULL,
                title TEXT NOT NULL,
                summary TEXT NOT NULL,
                payload_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS levels (
                level INTEGER PRIMARY KEY,
                slug TEXT NOT NULL,
                title TEXT NOT NULL,
                subtitle TEXT NOT NULL,
                payload_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS mcqs (
                id TEXT PRIMARY KEY,
                level INTEGER NOT NULL,
                module_id TEXT NOT NULL,
                payload_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS symbols (
                id TEXT PRIMARY KEY,
                category TEXT NOT NULL,
                payload_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS user_notes (
                module_id TEXT PRIMARY KEY,
                content TEXT NOT NULL DEFAULT '',
                bookmarked INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            CREATE TABLE IF NOT EXISTS mcq_progress (
                mcq_id TEXT PRIMARY KEY,
                level INTEGER NOT NULL,
                correct INTEGER NOT NULL,
                attempted_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            CREATE TABLE IF NOT EXISTS saved_circuits (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            );
            "#,
        )?;
        Ok(())
    }

    /// Idempotently seed SQLite from `data/seed/`.
    pub fn seed_from_dir(&mut self, seed_dir: impl AsRef<Path>) -> Result<(), StoreError> {
        let dir = seed_dir.as_ref();
        let curr_path = dir.join("curriculum.json");
        if curr_path.exists() {
            let text = fs::read_to_string(&curr_path)?;
            let curr: CurriculumDoc = serde_json::from_str(&text)?;
            let tx = self.conn.transaction()?;
            for lvl in &curr.levels {
                tx.execute(
                    "INSERT OR REPLACE INTO levels (level, slug, title, subtitle, payload_json) VALUES (?1, ?2, ?3, ?4, ?5)",
                    params![lvl.level, lvl.slug, lvl.title, lvl.subtitle, serde_json::to_string(lvl)?],
                )?;
                for m in &lvl.modules {
                    tx.execute(
                        "INSERT OR REPLACE INTO modules (id, level, title, summary, payload_json) VALUES (?1, ?2, ?3, ?4, ?5)",
                        params![m.id, lvl.level, m.title, m.summary, serde_json::to_string(m)?],
                    )?;
                }
            }
            tx.commit()?;
        }

        let mcq_path = dir.join("mcqs.json");
        if mcq_path.exists() {
            let text = fs::read_to_string(&mcq_path)?;
            let items: Vec<McqItem> = serde_json::from_str(&text)?;
            let tx = self.conn.transaction()?;
            for item in &items {
                tx.execute(
                    "INSERT OR REPLACE INTO mcqs (id, level, module_id, payload_json) VALUES (?1, ?2, ?3, ?4)",
                    params![item.id, item.level, item.module_id, serde_json::to_string(item)?],
                )?;
            }
            tx.commit()?;
        }

        let sym_path = dir.join("symbols.json");
        if sym_path.exists() {
            let text = fs::read_to_string(&sym_path)?;
            let syms: Vec<SymbolSpec> = serde_json::from_str(&text)?;
            let tx = self.conn.transaction()?;
            for s in &syms {
                tx.execute(
                    "INSERT OR REPLACE INTO symbols (id, category, payload_json) VALUES (?1, ?2, ?3)",
                    params![s.id, s.category, serde_json::to_string(s)?],
                )?;
            }
            tx.commit()?;
        }
        Ok(())
    }

    pub fn list_levels(&self) -> Result<Vec<crate::models::LevelDoc>, StoreError> {
        let mut stmt = self.conn.prepare("SELECT payload_json FROM levels ORDER BY level ASC")?;
        let rows = stmt.query_map([], |r| r.get::<_, String>(0))?;
        let mut out = Vec::new();
        for row in rows {
            out.push(serde_json::from_str(&row?)?);
        }
        Ok(out)
    }

    pub fn list_mcqs(&self, level: Option<u8>) -> Result<Vec<McqItem>, StoreError> {
        let mut out = Vec::new();
        if let Some(lvl) = level {
            let mut stmt = self.conn.prepare("SELECT payload_json FROM mcqs WHERE level = ?1 ORDER BY id ASC")?;
            let rows = stmt.query_map(params![lvl], |r| r.get::<_, String>(0))?;
            for row in rows {
                out.push(serde_json::from_str(&row?)?);
            }
        } else {
            let mut stmt = self.conn.prepare("SELECT payload_json FROM mcqs ORDER BY level ASC, id ASC")?;
            let rows = stmt.query_map([], |r| r.get::<_, String>(0))?;
            for row in rows {
                out.push(serde_json::from_str(&row?)?);
            }
        }
        Ok(out)
    }

    pub fn list_symbols(&self) -> Result<Vec<SymbolSpec>, StoreError> {
        let mut stmt = self.conn.prepare("SELECT payload_json FROM symbols ORDER BY category ASC, id ASC")?;
        let rows = stmt.query_map([], |r| r.get::<_, String>(0))?;
        let mut out = Vec::new();
        for row in rows {
            out.push(serde_json::from_str(&row?)?);
        }
        Ok(out)
    }

    pub fn save_note(&self, module_id: &str, content: &str, bookmarked: bool) -> Result<(), StoreError> {
        self.conn.execute(
            "INSERT INTO user_notes (module_id, content, bookmarked, updated_at) VALUES (?1, ?2, ?3, datetime('now'))
             ON CONFLICT(module_id) DO UPDATE SET content = excluded.content, bookmarked = excluded.bookmarked, updated_at = datetime('now')",
            params![module_id, content, bookmarked as i32],
        )?;
        Ok(())
    }

    pub fn list_notes(&self) -> Result<Vec<UserNote>, StoreError> {
        let mut stmt = self.conn.prepare("SELECT module_id, content, bookmarked, updated_at FROM user_notes")?;
        let rows = stmt.query_map([], |r| {
            Ok(UserNote {
                module_id: r.get(0)?,
                content: r.get(1)?,
                bookmarked: r.get::<_, i32>(2)? != 0,
                updated_at: r.get(3)?,
            })
        })?;
        let mut out = Vec::new();
        for row in rows {
            out.push(row?);
        }
        Ok(out)
    }

    pub fn record_mcq_attempt(&self, mcq_id: &str, level: u8, correct: bool) -> Result<(), StoreError> {
        self.conn.execute(
            "INSERT INTO mcq_progress (mcq_id, level, correct, attempted_at) VALUES (?1, ?2, ?3, datetime('now'))
             ON CONFLICT(mcq_id) DO UPDATE SET correct = excluded.correct, attempted_at = datetime('now')",
            params![mcq_id, level, correct as i32],
        )?;
        Ok(())
    }

    pub fn list_mcq_progress(&self) -> Result<Vec<McqProgress>, StoreError> {
        let mut stmt = self.conn.prepare("SELECT mcq_id, level, correct, attempted_at FROM mcq_progress")?;
        let rows = stmt.query_map([], |r| {
            Ok(McqProgress {
                mcq_id: r.get(0)?,
                level: r.get(1)?,
                correct: r.get::<_, i32>(2)? != 0,
                attempted_at: r.get(3)?,
            })
        })?;
        let mut out = Vec::new();
        for row in rows {
            out.push(row?);
        }
        Ok(out)
    }

    pub fn module_count(&self) -> Result<usize, StoreError> {
        let count: i64 = self.conn.query_row("SELECT COUNT(*) FROM modules", [], |r| r.get(0))?;
        Ok(count as usize)
    }

    /// Dynamically discover pluggable hands-on lab manifests inside `data/labs/`.
    /// Skips JSON schema files (e.g., `lab_schema.json`).
    pub fn discover_labs(labs_dir: impl AsRef<Path>) -> Result<Vec<LabManifest>, StoreError> {
        let dir = labs_dir.as_ref();
        let mut labs = Vec::new();
        if !dir.exists() {
            return Ok(labs);
        }
        for entry in fs::read_dir(dir)? {
            let entry = entry?;
            let path = entry.path();
            if path.extension().and_then(|e| e.to_str()) != Some("json") {
                continue;
            }
            if path.file_name().and_then(|n| n.to_str()) == Some("lab_schema.json") {
                continue;
            }
            let text = fs::read_to_string(&path)?;
            if let Ok(manifest) = serde_json::from_str::<LabManifest>(&text) {
                labs.push(manifest);
            }
        }
        labs.sort_by(|a, b| a.level.cmp(&b.level).then(a.id.cmp(&b.id)));
        Ok(labs)
    }
}
