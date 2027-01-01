use std::collections::VecDeque;

use serde::{Deserialize, Serialize};

use crate::components::{CylinderModel, DcvModel, FlowControlModel, SpoolPosition};
use crate::diagnostics::{detect_signal_overlaps, detect_system_warnings, DiagnosticIssue};
use crate::fluid::{FluidMedium, FluidProperties};

/// Snapshot emitted to the 60 FPS frontend telemetry stream & oscilloscope.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct TelemetrySample {
    pub time_s: f64,
    pub position_mm: f64,
    pub velocity_mm_s: f64,
    pub pressure_a_bar: f64,
    pub pressure_b_bar: f64,
    pub flow_l_min: f64,
    pub spool_state: SpoolPosition,
    pub signal_overlap: bool,
    pub diagnostics: Vec<DiagnosticIssue>,
}

/// Fixed-timestep (default 1 kHz) nodal lumped-parameter fluid power simulation kernel.
///
/// Models a supply source, directional control valve, meter-in/meter-out one-way flow
/// control restrictions, and a double-acting cylinder with compressible air or
/// near-incompressible hydraulic oil chambers.
#[derive(Debug, Clone)]
pub struct FluidSolver {
    pub fluid: FluidProperties,
    pub supply_pressure_bar: f64,
    pub relief_set_bar: f64,
    pub dcv: DcvModel,
    pub cylinder: CylinderModel,
    pub meter_in: FlowControlModel,
    pub meter_out: FlowControlModel,
    pub time_s: f64,
    /// Fixed integration step (seconds) — 0.001 s = 1 kHz
    pub dt_s: f64,
    /// Latest computed volumetric flow into active port (L/min)
    pub last_flow_l_min: f64,
    /// Bounded oscilloscope history ring buffer
    history: VecDeque<TelemetrySample>,
    max_history: usize,
}

impl FluidSolver {
    pub fn new_pneumatic_default() -> Self {
        let mut cyl = CylinderModel::new("cyl1", "1A1", 40.0, 16.0, 100.0);
        cyl.pressure_b_bar = 6.0;
        Self {
            fluid: FluidProperties::compressed_air(),
            supply_pressure_bar: 6.0,
            relief_set_bar: 10.0,
            dcv: DcvModel::new_5_2_bistable("dcv1", "1V1"),
            cylinder: cyl,
            meter_in: FlowControlModel { opening_pct: 100.0, max_area_m2: 1.8e-5 },
            meter_out: FlowControlModel { opening_pct: 45.0, max_area_m2: 1.8e-5 },
            time_s: 0.0,
            dt_s: 0.001,
            last_flow_l_min: 0.0,
            history: VecDeque::with_capacity(600),
            max_history: 600,
        }
    }

    pub fn new_hydraulic_default() -> Self {
        let mut cyl = CylinderModel::new("cyl1", "1A1", 63.0, 32.0, 120.0);
        cyl.external_load_n = 18_000.0;
        cyl.moving_mass_kg = 35.0;
        cyl.viscous_damping_n_s_m = 4500.0;
        cyl.pressure_b_bar = 120.0;
        Self {
            fluid: FluidProperties::hydraulic_oil(crate::fluid::IsoVgGrade::Vg46),
            supply_pressure_bar: 120.0,
            relief_set_bar: 140.0,
            dcv: DcvModel::new_4_2_hydraulic("dcv1", "1V1"),
            cylinder: cyl,
            meter_in: FlowControlModel { opening_pct: 100.0, max_area_m2: 2.8e-5 },
            meter_out: FlowControlModel { opening_pct: 70.0, max_area_m2: 2.8e-5 },
            time_s: 0.0,
            dt_s: 0.001,
            last_flow_l_min: 0.0,
            history: VecDeque::with_capacity(600),
            max_history: 600,
        }
    }

    /// Apply pilot pressures (bar gauge) to DCV ports 14/X (extend) and 12/Y (retract).
    pub fn set_pilots(&mut self, pilot_14_bar: f64, pilot_12_bar: f64) {
        self.dcv.pilot_14_bar = pilot_14_bar.max(0.0);
        self.dcv.pilot_12_bar = pilot_12_bar.max(0.0);
        self.dcv.update_spool();
    }

    /// Advance physics by one fixed timestep `dt_s`.
    pub fn step(&mut self) {
        let dt = self.dt_s;
        self.dcv.update_spool();

        let p_eff_supply = self.supply_pressure_bar.min(self.relief_set_bar);
        let a_cap = self.cylinder.area_cap_m2();
        let a_ann = self.cylinder.area_annular_m2();
        let dead_vol = 1.5e-5; // end-cap clearance volume (m^3)
        let x = self.cylinder.position_m;
        let v = self.cylinder.velocity_m_s;
        let stroke = self.cylinder.stroke_m();

        let vol_a = dead_vol + a_cap * x;
        let vol_b = dead_vol + a_ann * (stroke - x);

        let (p_target_a, p_target_b, area_a, area_b) = match self.dcv.spool {
            SpoolPosition::Extend => (
                p_eff_supply,
                0.0,
                self.meter_in.effective_area_m2(),
                self.meter_out.effective_area_m2(),
            ),
            SpoolPosition::Retract => (
                0.0,
                p_eff_supply,
                self.meter_out.effective_area_m2(),
                self.meter_in.effective_area_m2(),
            ),
            SpoolPosition::Center => (
                self.cylinder.pressure_a_bar,
                self.cylinder.pressure_b_bar,
                1e-9,
                1e-9,
            ),
        };

        // Orifice flow into chamber A and out of chamber B (signed).
        let q_a = self.fluid.orifice_flow_m3_s(
            area_a,
            p_target_a - self.cylinder.pressure_a_bar,
            p_eff_supply + 1.013,
        );
        let q_b = self.fluid.orifice_flow_m3_s(
            area_b,
            p_target_b - self.cylinder.pressure_b_bar,
            p_eff_supply + 1.013,
        );

        // Chamber pressure derivative: dP/dt = (beta_eff / V) * (Q - A*v)
        let (beta_a, beta_b) = match self.fluid.medium {
            FluidMedium::PneumaticAir => (
                1.4 * (self.cylinder.pressure_a_bar + 1.013) * 1e5,
                1.4 * (self.cylinder.pressure_b_bar + 1.013) * 1e5,
            ),
            FluidMedium::HydraulicOil => (
                self.fluid.bulk_modulus_pa * 0.08, // numerically damped lumped stiffness for 1 kHz Euler
                self.fluid.bulk_modulus_pa * 0.08,
            ),
        };

        let dp_a_bar = ((beta_a / vol_a) * (q_a - a_cap * v)) * dt * 1e-5;
        let dp_b_bar = ((beta_b / vol_b) * (q_b + a_ann * v)) * dt * 1e-5;

        self.cylinder.pressure_a_bar =
            (self.cylinder.pressure_a_bar + dp_a_bar).clamp(0.0, self.relief_set_bar * 1.15);
        self.cylinder.pressure_b_bar =
            (self.cylinder.pressure_b_bar + dp_b_bar).clamp(0.0, self.relief_set_bar * 1.15);

        // Force balance & kinematics (symplectic Euler).
        let f_a = self.cylinder.pressure_a_bar * 1e5 * a_cap;
        let f_b = self.cylinder.pressure_b_bar * 1e5 * a_ann;
        let f_load = if v.abs() > 1e-5 {
            self.cylinder.external_load_n.copysign(v)
        } else {
            self.cylinder.external_load_n.clamp(-(f_a - f_b).abs(), (f_a - f_b).abs())
        };
        let f_damp = self.cylinder.viscous_damping_n_s_m * v;
        let f_net = f_a - f_b - f_load - f_damp;

        let accel = f_net / self.cylinder.moving_mass_kg.max(0.5);
        let mut new_v = v + accel * dt;
        let mut new_x = x + new_v * dt;

        // End-cap mechanical stops
        if new_x <= 0.0 {
            new_x = 0.0;
            if new_v < 0.0 {
                new_v = 0.0;
            }
        } else if new_x >= stroke {
            new_x = stroke;
            if new_v > 0.0 {
                new_v = 0.0;
            }
        }

        self.cylinder.position_m = new_x;
        self.cylinder.velocity_m_s = new_v;
        self.last_flow_l_min = q_a.abs().max(q_b.abs()) * 60_000.0;
        self.time_s += dt;
    }

    /// Advance by multiple 1 kHz sub-steps (e.g., 16 sub-steps = ~60 FPS frame) and record telemetry.
    pub fn step_frame(&mut self, substeps: usize) -> TelemetrySample {
        for _ in 0..substeps.max(1) {
            self.step();
        }
        let sample = self.sample();
        if self.history.len() >= self.max_history {
            self.history.pop_front();
        }
        self.history.push_back(sample.clone());
        sample
    }

    pub fn sample(&self) -> TelemetrySample {
        let mut diagnostics = detect_signal_overlaps(std::slice::from_ref(&self.dcv));
        diagnostics.extend(detect_system_warnings(
            &self.fluid,
            1.0,
            self.supply_pressure_bar,
            self.relief_set_bar,
        ));
        TelemetrySample {
            time_s: self.time_s,
            position_mm: self.cylinder.position_mm(),
            velocity_mm_s: self.cylinder.velocity_mm_s(),
            pressure_a_bar: self.cylinder.pressure_a_bar,
            pressure_b_bar: self.cylinder.pressure_b_bar,
            flow_l_min: self.last_flow_l_min,
            spool_state: self.dcv.spool,
            signal_overlap: self.dcv.signal_overlap,
            diagnostics,
        }
    }

    pub fn history(&self) -> &VecDeque<TelemetrySample> {
        &self.history
    }

    pub fn reset(&mut self) {
        self.time_s = 0.0;
        self.cylinder.position_m = 0.0;
        self.cylinder.velocity_m_s = 0.0;
        self.cylinder.pressure_a_bar = 0.0;
        self.cylinder.pressure_b_bar = self.supply_pressure_bar;
        self.dcv.spool = SpoolPosition::Retract;
        self.dcv.pilot_14_bar = 0.0;
        self.dcv.pilot_12_bar = 0.0;
        self.dcv.signal_overlap = false;
        self.last_flow_l_min = 0.0;
        self.history.clear();
    }
}
