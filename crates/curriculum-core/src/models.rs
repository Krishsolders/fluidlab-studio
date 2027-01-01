use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CurriculumDoc {
    pub schema_version: String,
    pub title: String,
    pub backbone_source: String,
    pub levels: Vec<LevelDoc>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct LevelDoc {
    pub level: u8,
    pub slug: String,
    pub title: String,
    pub subtitle: String,
    pub pdf_sources: Vec<String>,
    pub research_spotlight: ResearchSpotlight,
    pub modules: Vec<ModuleDoc>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ResearchSpotlight {
    pub title: String,
    pub summary: String,
    pub themes: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ModuleDoc {
    pub id: String,
    pub title: String,
    pub summary: String,
    pub standards: Vec<String>,
    pub pdf_ref: String,
    #[serde(default)]
    pub calculator_id: Option<String>,
    pub sections: Vec<ModuleSection>,
    #[serde(default)]
    pub formulas: Vec<FormulaBlock>,
    #[serde(default)]
    pub table: Option<ComparisonTable>,
    pub real_world: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ModuleSection {
    pub heading: String,
    pub body: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FormulaBlock {
    pub label: String,
    pub latex: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct ComparisonTable {
    pub caption: String,
    pub headers: Vec<String>,
    pub rows: Vec<Vec<String>>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct McqItem {
    pub id: String,
    pub level: u8,
    pub module_id: String,
    pub question: String,
    pub options: Vec<String>,
    pub correct_index: usize,
    pub explanation: String,
    pub standards: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SymbolSpec {
    pub id: String,
    pub category: String,
    pub name: String,
    pub iso_ref: String,
    pub bis_ref: String,
    pub pneumatic_ports: Vec<String>,
    pub hydraulic_ports: Vec<String>,
    pub description: String,
    pub typical_range: String,
    pub notes: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TelemetryAssertion {
    pub metric: String,
    pub operator: String,
    pub value: f64,
    #[serde(default)]
    pub max_value: Option<f64>,
    pub unit: String,
    pub label: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct LabManifest {
    pub id: String,
    pub level: u8,
    pub title: String,
    #[serde(default)]
    pub domain: Option<String>,
    #[serde(default)]
    pub estimated_minutes: Option<u32>,
    #[serde(default)]
    pub standards: Vec<String>,
    pub objectives: Vec<String>,
    pub starter_circuit: String,
    #[serde(default)]
    pub expected_telemetry_assertions: Vec<TelemetryAssertion>,
    pub notes: String,
    #[serde(default)]
    pub author: Option<String>,
    #[serde(default)]
    pub version: Option<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct UserNote {
    pub module_id: String,
    pub content: String,
    pub bookmarked: bool,
    pub updated_at: String,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct McqProgress {
    pub mcq_id: String,
    pub level: u8,
    pub correct: bool,
    pub attempted_at: String,
}
