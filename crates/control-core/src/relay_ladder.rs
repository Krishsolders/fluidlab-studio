use serde::{Deserialize, Serialize};

use crate::engine::ControlEngine;
use crate::io_bus::VirtualIOBus;

/// Latching dominance mode (IEC 60617 safety behavior).
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum LatchMode {
    /// STOP NC contact sits outside START || K1 branch: STOP always wins (safe default).
    DominantOff,
    /// STOP NC contact sits inside seal-in branch only: START wins if both pressed.
    DominantOn,
}

/// IEC 61131-3 style ON-delay timer primitive (usable by relay & future PLC engines).
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct OnDelayTimer {
    pub preset_s: f64,
    pub elapsed_s: f64,
    pub q: bool,
}

impl OnDelayTimer {
    pub fn new(preset_s: f64) -> Self {
        Self { preset_s, elapsed_s: 0.0, q: false }
    }

    pub fn update(&mut self, input: bool, dt_s: f64) -> bool {
        if input {
            self.elapsed_s = (self.elapsed_s + dt_s.max(0.0)).min(self.preset_s);
            self.q = self.elapsed_s >= self.preset_s;
        } else {
            self.elapsed_s = 0.0;
            self.q = false;
        }
        self.q
    }
}

/// Built-in deterministic 24V DC relay / latching / reciprocation / cascade engine.
///
/// Standard VirtualIOBus address map:
/// - `DI0` = START pushbutton (NO)
/// - `DI1` = STOP pushbutton (NC contact wired true when NOT pressed; false when pressed)
/// - `DI2` = Limit switch 1S1 (`a0`, Cylinder A retracted)
/// - `DI3` = Limit switch 1S2 (`a1`, Cylinder A extended)
/// - `DI4` = Limit switch 2S1 (`b0`, Cylinder B retracted)
/// - `DI5` = Limit switch 2S2 (`b1`, Cylinder B extended)
/// - `DO0` = Solenoid 1M1 (A+)
/// - `DO1` = Solenoid 1M2 (A−)
/// - `DO2` = Solenoid 2M1 (B+)
/// - `DO3` = Solenoid 2M2 (B−)
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct RelayLadderEngine {
    pub latch_mode: LatchMode,
    /// Relay K1 (Main Run / Group 1 Latch)
    pub k1_energized: bool,
    /// Relay K2 (Cascade Group 2 Latch for A+B+B−A−)
    pub k2_energized: bool,
    /// Cascade mode toggles between single-cylinder reciprocation and A+B+B−A−
    pub cascade_abba_enabled: bool,
    /// Optional dwell timer before retraction
    pub dwell_timer: OnDelayTimer,
    pub scan_count: u64,
}

impl RelayLadderEngine {
    pub fn new(latch_mode: LatchMode) -> Self {
        Self {
            latch_mode,
            k1_energized: false,
            k2_energized: false,
            cascade_abba_enabled: false,
            dwell_timer: OnDelayTimer::new(0.0),
            scan_count: 0,
        }
    }

    /// Evaluate a single latching rung boolean equation.
    pub fn eval_latch(mode: LatchMode, start_pressed: bool, stop_pressed: bool, prev_k: bool) -> bool {
        let stop_nc = !stop_pressed;
        match mode {
            LatchMode::DominantOff => stop_nc && (start_pressed || prev_k),
            LatchMode::DominantOn => start_pressed || (stop_nc && prev_k),
        }
    }
}

impl ControlEngine for RelayLadderEngine {
    fn engine_name(&self) -> &'static str {
        "FluidLab 24V DC Relay Ladder Engine v1"
    }

    fn scan(&mut self, bus: &mut dyn VirtualIOBus, dt_s: f64) {
        self.scan_count += 1;

        let start = bus.read_di("DI0");
        let stop_pressed = bus.read_di("DI1");
        let a0 = bus.read_di("DI2");
        let a1 = bus.read_di("DI3");
        let b0 = bus.read_di("DI4");
        let b1 = bus.read_di("DI5");

        // Rung 1: Main K1 seal-in latching relay
        self.k1_energized = Self::eval_latch(self.latch_mode, start, stop_pressed, self.k1_energized);

        if !self.k1_energized {
            self.k2_energized = false;
            self.dwell_timer.update(false, dt_s);
            bus.write_do("DO0", false);
            bus.write_do("DO1", false);
            bus.write_do("DO2", false);
            bus.write_do("DO3", false);
            return;
        }

        if !self.cascade_abba_enabled {
            // Single-cylinder continuous reciprocation: A+ then (optional dwell) A−
            let ext_cmd = a0;
            let ret_raw = a1;
            let ret_cmd = if self.dwell_timer.preset_s > 0.0 {
                self.dwell_timer.update(ret_raw, dt_s)
            } else {
                ret_raw
            };
            bus.write_do("DO0", ext_cmd);
            bus.write_do("DO1", ret_cmd && !ext_cmd);
            bus.write_do("DO2", false);
            bus.write_do("DO3", false);
        } else {
            // Conflict-free 2-group cascade for A+ B+ | B− A−
            // Group 1 (k2 == false): A+ then B+
            // Group 2 (k2 == true):  B− then A−
            if !self.k2_energized && b1 {
                self.k2_energized = true;
            } else if self.k2_energized && a0 && b0 {
                self.k2_energized = false;
            }

            let sol_a_plus = !self.k2_energized && a0 && b0;
            let sol_b_plus = !self.k2_energized && a1;
            let sol_b_minus = self.k2_energized && b1;
            let sol_a_minus = self.k2_energized && b0 && a1;

            bus.write_do("DO0", sol_a_plus);
            bus.write_do("DO1", sol_a_minus);
            bus.write_do("DO2", sol_b_plus);
            bus.write_do("DO3", sol_b_minus);
        }
    }

    fn reset(&mut self) {
        self.k1_energized = false;
        self.k2_energized = false;
        self.dwell_timer.update(false, 0.0);
        self.scan_count = 0;
    }
}
