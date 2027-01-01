pub mod models;
pub mod store;

pub use models::*;
pub use store::{CurriculumStore, StoreError};

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::PathBuf;

    #[test]
    fn seeds_sqlite_from_workspace_json_and_discovers_labs() {
        let root = PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../..");
        let mut store = CurriculumStore::open_in_memory().unwrap();
        store.seed_from_dir(root.join("data/seed")).unwrap();

        let levels = store.list_levels().unwrap();
        assert_eq!(levels.len(), 5, "should load all 5 open levels");
        assert_eq!(store.module_count().unwrap(), 20, "should load 20 enriched modules");

        let mcqs = store.list_mcqs(None).unwrap();
        assert!(mcqs.len() >= 30, "expected >= 30 MCQs, got {}", mcqs.len());

        let syms = store.list_symbols().unwrap();
        assert!(syms.len() >= 15, "expected >= 15 symbols, got {}", syms.len());

        let labs = CurriculumStore::discover_labs(root.join("data/labs")).unwrap();
        assert_eq!(labs.len(), 2, "should discover 2 example lab manifests");
    }

    #[test]
    fn notes_bookmarks_and_mcq_scores_persist_independently() {
        let store = CurriculumStore::open_in_memory().unwrap();
        store.save_note("l1-m1", "Check Pascal unit conversion bar -> MPa", true).unwrap();
        let notes = store.list_notes().unwrap();
        assert_eq!(notes.len(), 1);
        assert!(notes[0].bookmarked);
        assert!(notes[0].content.contains("Pascal"));

        store.record_mcq_attempt("mcq-101", 1, true).unwrap();
        let prog = store.list_mcq_progress().unwrap();
        assert_eq!(prog.len(), 1);
        assert!(prog[0].correct);
    }
}
