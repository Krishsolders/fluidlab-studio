use serde::{Deserialize, Serialize};

use crate::components::DcvModel;
use crate::fluid::{FluidMedium, FluidProperties};

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum DiagnosticSeverity {
    Info,
    Warning,
    Error,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DiagnosticIssue {
    pub code: String,
    pub severity: DiagnosticSeverity,
    pub component_id: String,
    pub message: String,
    pub standard_ref: String,
}

/// Detect opposing pilot signal conflicts (signal overlap) on bistable DCVs.
pub fn detect_signal_overlaps(dcvs: &[DcvModel]) -> Vec<DiagnosticIssue> {
    let mut issues = Vec::new();
    for v in dcvs {
        if v.bistable && v.pilot_14_bar >= v.shift_threshold_bar && v.pilot_12_bar >= v.shift_threshold_bar {
            issues.push(DiagnosticIssue {
                code: "PILOT_SIGNAL_OVERLAP".to_string(),
                severity: DiagnosticSeverity::Error,
                component_id: v.id.clone(),
                message: format!(
                    "Valve {} ({}) has simultaneous pressurized pilots: 14/X = {:.1} bar and 12/Y = {:.1} bar. Spool is locked; use cascade or step-counter isolation.",
                    v.label, v.id, v.pilot_14_bar, v.pilot_12_bar
                ),
                standard_ref: "ISO 5599 / ISO 1219-2".to_string(),
            });
        }
    }
    issues
}

/// Check hydraulic suction cavitation risk and over-pressure relief activation.
pub fn detect_system_warnings(
    fluid: &FluidProperties,
    suction_pressure_bar_abs: f64,
    supply_pressure_bar: f64,
    relief_set_bar: f64,
) -> Vec<DiagnosticIssue> {
    let mut issues = Vec::new();
    if fluid.medium == FluidMedium::HydraulicOil
        && suction_pressure_bar_abs <= fluid.vapor_pressure_bar + 0.15
    {
        issues.push(DiagnosticIssue {
            code: "CAVITATION_RISK".to_string(),
            severity: DiagnosticSeverity::Warning,
            component_id: "pump".to_string(),
            message: format!(
                "Pump suction pressure ({:.2} bar abs) approaches oil vapor pressure ({:.2} bar abs). Risk of cavitation pitting.",
                suction_pressure_bar_abs, fluid.vapor_pressure_bar
            ),
            standard_ref: "ISO 4413".to_string(),
        });
    }
    if supply_pressure_bar > relief_set_bar {
        issues.push(DiagnosticIssue {
            code: "RELIEF_BYPASS_ACTIVE".to_string(),
            severity: DiagnosticSeverity::Warning,
            component_id: "relief".to_string(),
            message: format!(
                "Supply pressure ({:.1} bar) exceeded relief cracking set point ({:.1} bar); excess flow diverted.",
                supply_pressure_bar, relief_set_bar
            ),
            standard_ref: "ISO 4413 / IS 7513".to_string(),
        });
    }
    issues
}
