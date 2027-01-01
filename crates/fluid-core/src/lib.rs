pub mod components;
pub mod diagnostics;
pub mod fluid;
pub mod solver;

pub use components::{
    AccumulatorModel, CenterCondition, CylinderModel, DcvModel, FlowControlModel, PortNotation,
    PortRole, SpoolPosition,
};
pub use diagnostics::{detect_signal_overlaps, detect_system_warnings, DiagnosticIssue, DiagnosticSeverity};
pub use fluid::{FluidMedium, FluidProperties, IsoVgGrade};
pub use solver::{FluidSolver, TelemetrySample};

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn orifice_flow_is_zero_with_zero_dp_and_symmetric_with_sign() {
        let oil = FluidProperties::hydraulic_oil(IsoVgGrade::Vg46);
        assert_eq!(oil.orifice_flow_m3_s(1e-5, 0.0, 100.0), 0.0);
        let q_pos = oil.orifice_flow_m3_s(1e-5, 10.0, 100.0);
        let q_neg = oil.orifice_flow_m3_s(1e-5, -10.0, 100.0);
        assert!(q_pos > 0.0);
        assert!((q_pos + q_neg).abs() < 1e-12);
    }

    #[test]
    fn reynolds_and_iso_vg_grades_match_standard() {
        assert_eq!(IsoVgGrade::Vg46.range_cst(), (41.4, 50.6));
        let oil = FluidProperties::hydraulic_oil(IsoVgGrade::Vg46);
        assert!((oil.kinematic_viscosity_cst() - 46.0).abs() < 1e-6);
        let re = oil.reynolds_number(1.5, 0.016);
        assert_eq!(FluidProperties::flow_regime(re), "Laminar");
    }

    #[test]
    fn pneumatic_cylinder_extends_and_retracts_under_5_2_dcv() {
        let mut sim = FluidSolver::new_pneumatic_default();
        // Extend pilot 14 energized
        sim.set_pilots(6.0, 0.0);
        for _ in 0..800 {
            sim.step();
        }
        assert!(sim.cylinder.position_mm() > 50.0, "cylinder should extend, got {}", sim.cylinder.position_mm());
        assert!(!sim.dcv.signal_overlap);

        // Retract pilot 12 energized
        sim.set_pilots(0.0, 6.0);
        for _ in 0..1200 {
            sim.step();
        }
        assert!(sim.cylinder.position_mm() < 20.0, "cylinder should retract, got {}", sim.cylinder.position_mm());
    }

    #[test]
    fn signal_overlap_detected_when_both_pilots_pressurized() {
        let mut dcv = DcvModel::new_5_2_bistable("1V1", "Main DCV");
        dcv.pilot_14_bar = 6.0;
        dcv.pilot_12_bar = 6.0;
        dcv.update_spool();
        assert!(dcv.signal_overlap);
        let issues = detect_signal_overlaps(&[dcv]);
        assert_eq!(issues.len(), 1);
        assert_eq!(issues[0].code, "PILOT_SIGNAL_OVERLAP");
    }

    #[test]
    fn accumulator_polytropic_sizing_is_positive_and_reasonable() {
        let v0 = AccumulatorModel::size_volume_l(2.0, 72.0, 80.0, 140.0, 1.4);
        assert!(v0 > 5.0 && v0 < 12.0, "expected realistic V0, got {}", v0);
    }

    #[test]
    fn dual_port_notation_switches_between_iso_5599_and_iso_1219() {
        assert_eq!(PortNotation::PneumaticIso5599.label_for(PortRole::Supply), "1");
        assert_eq!(PortNotation::HydraulicIso1219.label_for(PortRole::Supply), "P");
        assert_eq!(PortNotation::PneumaticIso5599.label_for(PortRole::PilotExtend), "14");
        assert_eq!(PortNotation::HydraulicIso1219.label_for(PortRole::PilotExtend), "X");
    }
}
