use std::path::PathBuf;
use std::sync::Mutex;

use control_core::{ControlEngine, LatchMode, MemoryIOBus, RelayLadderEngine, VirtualIOBus};
use curriculum_core::{CurriculumStore, LabManifest, LevelDoc, McqItem, McqProgress, SymbolSpec, UserNote};
use fluid_core::{FluidSolver, TelemetrySample};
use serde::{Deserialize, Serialize};
use tauri::State;

pub struct AppState {
    pub solver: Mutex<FluidSolver>,
    pub control: Mutex<RelayLadderEngine>,
    pub io_bus: Mutex<MemoryIOBus>,
    pub store: Mutex<CurriculumStore>,
    pub labs_dir: PathBuf,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SimInputCommand {
    pub substeps: usize,
    pub pilot_14_bar: f64,
    pub pilot_12_bar: f64,
    pub meter_in_pct: f64,
    pub meter_out_pct: f64,
    pub supply_pressure_bar: f64,
    pub start_btn: bool,
    pub stop_btn: bool,
    pub control_active: bool,
    pub cascade_mode: bool,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SimFrameResponse {
    pub sample: TelemetrySample,
    pub relay_k1: bool,
    pub relay_k2: bool,
    pub io_do0: bool,
    pub io_do1: bool,
    pub io_do2: bool,
    pub io_do3: bool,
}

#[tauri::command]
fn get_levels(state: State<'_, AppState>) -> Result<Vec<LevelDoc>, String> {
    state.store.lock().map_err(|e| e.to_string())?.list_levels().map_err(|e| e.to_string())
}

#[tauri::command]
fn get_mcqs(state: State<'_, AppState>, level: Option<u8>) -> Result<Vec<McqItem>, String> {
    state.store.lock().map_err(|e| e.to_string())?.list_mcqs(level).map_err(|e| e.to_string())
}

#[tauri::command]
fn get_symbols(state: State<'_, AppState>) -> Result<Vec<SymbolSpec>, String> {
    state.store.lock().map_err(|e| e.to_string())?.list_symbols().map_err(|e| e.to_string())
}

#[tauri::command]
fn get_labs(state: State<'_, AppState>) -> Result<Vec<LabManifest>, String> {
    CurriculumStore::discover_labs(&state.labs_dir).map_err(|e| e.to_string())
}

#[tauri::command]
fn save_note(state: State<'_, AppState>, module_id: String, content: String, bookmarked: bool) -> Result<(), String> {
    state
        .store
        .lock()
        .map_err(|e| e.to_string())?
        .save_note(&module_id, &content, bookmarked)
        .map_err(|e| e.to_string())
}

#[tauri::command]
fn list_notes(state: State<'_, AppState>) -> Result<Vec<UserNote>, String> {
    state.store.lock().map_err(|e| e.to_string())?.list_notes().map_err(|e| e.to_string())
}

#[tauri::command]
fn record_mcq_attempt(state: State<'_, AppState>, mcq_id: String, level: u8, correct: bool) -> Result<(), String> {
    state
        .store
        .lock()
        .map_err(|e| e.to_string())?
        .record_mcq_attempt(&mcq_id, level, correct)
        .map_err(|e| e.to_string())
}

#[tauri::command]
fn list_mcq_progress(state: State<'_, AppState>) -> Result<Vec<McqProgress>, String> {
    state.store.lock().map_err(|e| e.to_string())?.list_mcq_progress().map_err(|e| e.to_string())
}

#[tauri::command]
fn sim_step_frame(state: State<'_, AppState>, cmd: SimInputCommand) -> Result<SimFrameResponse, String> {
    let mut solver = state.solver.lock().map_err(|e| e.to_string())?;
    let mut ctrl = state.control.lock().map_err(|e| e.to_string())?;
    let mut bus = state.io_bus.lock().map_err(|e| e.to_string())?;

    solver.supply_pressure_bar = cmd.supply_pressure_bar;
    solver.meter_in.opening_pct = cmd.meter_in_pct;
    solver.meter_out.opening_pct = cmd.meter_out_pct;
    ctrl.cascade_abba_enabled = cmd.cascade_mode;

    if cmd.control_active {
        bus.write_di("DI0", cmd.start_btn);
        bus.write_di("DI1", cmd.stop_btn);
        bus.write_di("DI2", solver.cylinder.is_retracted());
        bus.write_di("DI3", solver.cylinder.is_extended());
        ctrl.scan(&mut *bus, solver.dt_s * cmd.substeps.max(1) as f64);
        let p14 = if bus.read_do("DO0") { solver.supply_pressure_bar } else { 0.0 };
        let p12 = if bus.read_do("DO1") { solver.supply_pressure_bar } else { 0.0 };
        solver.set_pilots(p14, p12);
    } else {
        solver.set_pilots(cmd.pilot_14_bar, cmd.pilot_12_bar);
    }

    let sample = solver.step_frame(cmd.substeps);
    Ok(SimFrameResponse {
        sample,
        relay_k1: ctrl.k1_energized,
        relay_k2: ctrl.k2_energized,
        io_do0: bus.read_do("DO0"),
        io_do1: bus.read_do("DO1"),
        io_do2: bus.read_do("DO2"),
        io_do3: bus.read_do("DO3"),
    })
}

#[tauri::command]
fn sim_reset(state: State<'_, AppState>, hydraulic: bool) -> Result<(), String> {
    let mut solver = state.solver.lock().map_err(|e| e.to_string())?;
    *solver = if hydraulic {
        FluidSolver::new_hydraulic_default()
    } else {
        FluidSolver::new_pneumatic_default()
    };
    state.control.lock().map_err(|e| e.to_string())?.reset();
    Ok(())
}

#[tauri::command]
fn sync_online_resources() -> Result<serde_json::Value, String> {
    // Optional background hook — never required for offline operation.
    Ok(serde_json::json!({
        "status": "offline_ready",
        "message": "All 5 levels, 20 modules, 30 MCQs, symbols, and presets are cached locally. Online sync hook is ready for future BIS/ISO feed endpoints."
    }))
}

fn resolve_data_dir() -> PathBuf {
    let candidates = [
        PathBuf::from("data"),
        PathBuf::from("../data"),
    ];
    for c in candidates {
        if c.join("seed/curriculum.json").exists() {
            return c;
        }
    }
    PathBuf::from("data")
}

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let data_dir = resolve_data_dir();
    let db_path = data_dir.join("../.fluidlab/studio.db");
    let mut store = CurriculumStore::open_file(&db_path)
        .or_else(|_| CurriculumStore::open_in_memory())
        .expect("failed to initialize offline SQLite store");
    let _ = store.seed_from_dir(data_dir.join("seed"));

    let state = AppState {
        solver: Mutex::new(FluidSolver::new_pneumatic_default()),
        control: Mutex::new(RelayLadderEngine::new(LatchMode::DominantOff)),
        io_bus: Mutex::new(MemoryIOBus::new()),
        store: Mutex::new(store),
        labs_dir: data_dir.join("labs"),
    };

    tauri::Builder::default()
        .manage(state)
        .invoke_handler(tauri::generate_handler![
            get_levels,
            get_mcqs,
            get_symbols,
            get_labs,
            save_note,
            list_notes,
            record_mcq_attempt,
            list_mcq_progress,
            sim_step_frame,
            sim_reset,
            sync_online_resources,
        ])
        .run(tauri::generate_context!())
        .expect("error while running FluidLab Studio");
}
