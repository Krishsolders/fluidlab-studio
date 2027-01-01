use serde::{Deserialize, Serialize};

/// Dual port notation toggle matching ISO 5599 (pneumatic) and ISO 1219 (hydraulic).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum PortNotation {
    PneumaticIso5599,
    HydraulicIso1219,
}

impl PortNotation {
    /// Translate a canonical port role to the selected standard label.
    pub fn label_for(self, role: PortRole) -> &'static str {
        match (self, role) {
            (Self::PneumaticIso5599, PortRole::Supply) => "1",
            (Self::PneumaticIso5599, PortRole::WorkingExtend) => "4",
            (Self::PneumaticIso5599, PortRole::WorkingRetract) => "2",
            (Self::PneumaticIso5599, PortRole::ExhaustA) => "5",
            (Self::PneumaticIso5599, PortRole::ExhaustB) => "3",
            (Self::PneumaticIso5599, PortRole::PilotExtend) => "14",
            (Self::PneumaticIso5599, PortRole::PilotRetract) => "12",
            (Self::PneumaticIso5599, PortRole::Drain) => "L",

            (Self::HydraulicIso1219, PortRole::Supply) => "P",
            (Self::HydraulicIso1219, PortRole::WorkingExtend) => "A",
            (Self::HydraulicIso1219, PortRole::WorkingRetract) => "B",
            (Self::HydraulicIso1219, PortRole::ExhaustA) => "T1",
            (Self::HydraulicIso1219, PortRole::ExhaustB) => "T2",
            (Self::HydraulicIso1219, PortRole::PilotExtend) => "X",
            (Self::HydraulicIso1219, PortRole::PilotRetract) => "Y",
            (Self::HydraulicIso1219, PortRole::Drain) => "L",
        }
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum PortRole {
    Supply,
    WorkingExtend,
    WorkingRetract,
    ExhaustA,
    ExhaustB,
    PilotExtend,
    PilotRetract,
    Drain,
}

/// Center position options for 4/3 or 5/3 directional control valves.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum CenterCondition {
    Closed,
    Open,
    Tandem,
    Float,
}

/// Directional control valve spool position.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum SpoolPosition {
    /// Rest / retract position (1 -> 2, 4 -> 5 / P -> B, A -> T)
    Retract,
    /// Center neutral (only used for 3-position valves)
    Center,
    /// Energized / extend position (1 -> 4, 2 -> 3 / P -> A, B -> T)
    Extend,
}

/// Directional control valve model (3/2, 4/2, 5/2, 5/3).
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DcvModel {
    pub id: String,
    pub label: String,
    pub ways: u8,
    pub positions: u8,
    pub bistable: bool,
    pub center: Option<CenterCondition>,
    pub spool: SpoolPosition,
    /// Pilot port 14 / X pressure (bar gauge)
    pub pilot_14_bar: f64,
    /// Pilot port 12 / Y pressure (bar gauge)
    pub pilot_12_bar: f64,
    /// Minimum pilot shifting pressure (bar gauge)
    pub shift_threshold_bar: f64,
    /// Nominal effective orifice area (m^2)
    pub orifice_area_m2: f64,
    /// Whether the valve is currently stalled by opposing pilot signals
    pub signal_overlap: bool,
}

impl DcvModel {
    pub fn new_5_2_bistable(id: impl Into<String>, label: impl Into<String>) -> Self {
        Self {
            id: id.into(),
            label: label.into(),
            ways: 5,
            positions: 2,
            bistable: true,
            center: None,
            spool: SpoolPosition::Retract,
            pilot_14_bar: 0.0,
            pilot_12_bar: 0.0,
            shift_threshold_bar: 1.5,
            orifice_area_m2: 1.8e-5,
            signal_overlap: false,
        }
    }

    pub fn new_4_2_hydraulic(id: impl Into<String>, label: impl Into<String>) -> Self {
        Self {
            id: id.into(),
            label: label.into(),
            ways: 4,
            positions: 2,
            bistable: true,
            center: None,
            spool: SpoolPosition::Retract,
            pilot_14_bar: 0.0,
            pilot_12_bar: 0.0,
            shift_threshold_bar: 2.0,
            orifice_area_m2: 2.4e-5,
            signal_overlap: false,
        }
    }

    /// Update spool state given pilot signals; flags simultaneous opposing signals.
    pub fn update_spool(&mut self) {
        let p14 = self.pilot_14_bar >= self.shift_threshold_bar;
        let p12 = self.pilot_12_bar >= self.shift_threshold_bar;
        if self.bistable && p14 && p12 {
            self.signal_overlap = true;
            // Spool freezes in previous state due to opposing trapped pilot forces.
            return;
        }
        self.signal_overlap = false;
        if p14 && !p12 {
            self.spool = SpoolPosition::Extend;
        } else if p12 && !p14 {
            self.spool = SpoolPosition::Retract;
        } else if !self.bistable {
            self.spool = if self.positions == 3 {
                SpoolPosition::Center
            } else {
                SpoolPosition::Retract
            };
        }
    }
}

/// Linear double-acting cylinder model (ISO 1219 §8.1).
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct CylinderModel {
    pub id: String,
    pub label: String,
    pub bore_mm: f64,
    pub rod_mm: f64,
    pub stroke_mm: f64,
    pub moving_mass_kg: f64,
    pub external_load_n: f64,
    pub viscous_damping_n_s_m: f64,
    /// Current stroke position (m)
    pub position_m: f64,
    /// Current piston velocity (m/s)
    pub velocity_m_s: f64,
    /// Cap-end chamber pressure A (bar gauge)
    pub pressure_a_bar: f64,
    /// Rod-end chamber pressure B (bar gauge)
    pub pressure_b_bar: f64,
}

impl CylinderModel {
    pub fn new(id: impl Into<String>, label: impl Into<String>, bore_mm: f64, rod_mm: f64, stroke_mm: f64) -> Self {
        Self {
            id: id.into(),
            label: label.into(),
            bore_mm,
            rod_mm,
            stroke_mm,
            moving_mass_kg: 4.5,
            external_load_n: 180.0,
            viscous_damping_n_s_m: 120.0,
            position_m: 0.0,
            velocity_m_s: 0.0,
            pressure_a_bar: 0.0,
            pressure_b_bar: 0.0,
        }
    }

    pub fn area_cap_m2(&self) -> f64 {
        let d = self.bore_mm * 1e-3;
        std::f64::consts::PI * d * d * 0.25
    }

    pub fn area_annular_m2(&self) -> f64 {
        let d_b = self.bore_mm * 1e-3;
        let d_r = self.rod_mm * 1e-3;
        std::f64::consts::PI * (d_b * d_b - d_r * d_r) * 0.25
    }

    pub fn stroke_m(&self) -> f64 {
        self.stroke_mm * 1e-3
    }

    pub fn is_retracted(&self) -> bool {
        self.position_m <= self.stroke_m() * 0.02
    }

    pub fn is_extended(&self) -> bool {
        self.position_m >= self.stroke_m() * 0.98
    }

    pub fn position_mm(&self) -> f64 {
        self.position_m * 1e3
    }

    pub fn velocity_mm_s(&self) -> f64 {
        self.velocity_m_s * 1e3
    }
}

/// One-way flow control (throttle-check) valve setting.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct FlowControlModel {
    pub opening_pct: f64,
    pub max_area_m2: f64,
}

impl FlowControlModel {
    pub fn effective_area_m2(&self) -> f64 {
        let frac = (self.opening_pct / 100.0).clamp(0.05, 1.0);
        self.max_area_m2 * frac
    }
}

/// Gas-loaded hydraulic accumulator model (polytropic N2 compression).
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct AccumulatorModel {
    pub precharge_bar: f64,
    pub volume_l: f64,
    pub polytropic_n: f64,
    pub current_pressure_bar: f64,
    pub stored_fluid_l: f64,
}

impl AccumulatorModel {
    /// Required pre-charged gas volume V0 (liters) for target usable discharge delta_v_l.
    pub fn size_volume_l(delta_v_l: f64, p0_bar: f64, p1_bar: f64, p2_bar: f64, n: f64) -> f64 {
        if p0_bar <= 0.0 || p1_bar <= p0_bar || p2_bar <= p1_bar || n <= 0.0 {
            return 0.0;
        }
        let num = delta_v_l * (p1_bar / p0_bar).powf(1.0 / n);
        let den = 1.0 - (p1_bar / p2_bar).powf(1.0 / n);
        if den <= 1e-9 { 0.0 } else { num / den }
    }
}
