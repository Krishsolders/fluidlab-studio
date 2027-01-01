pub mod engine;
pub mod io_bus;
pub mod relay_ladder;

pub use engine::ControlEngine;
pub use io_bus::{AnalogInput, AnalogOutput, DigitalInput, DigitalOutput, IoSnapshot, MemoryIOBus, VirtualIOBus};
pub use relay_ladder::{LatchMode, OnDelayTimer, RelayLadderEngine};

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn dominant_off_latching_safety_wins_when_both_pressed() {
        assert!(RelayLadderEngine::eval_latch(LatchMode::DominantOff, true, false, false));
        assert!(RelayLadderEngine::eval_latch(LatchMode::DominantOff, false, false, true));
        assert!(!RelayLadderEngine::eval_latch(LatchMode::DominantOff, true, true, true));
    }

    #[test]
    fn dominant_on_latching_start_wins_when_both_pressed() {
        assert!(RelayLadderEngine::eval_latch(LatchMode::DominantOn, true, true, false));
        assert!(!RelayLadderEngine::eval_latch(LatchMode::DominantOn, false, true, true));
    }

    #[test]
    fn virtual_io_bus_decouples_relay_engine_from_physics() {
        let mut bus = MemoryIOBus::new();
        let mut engine = RelayLadderEngine::new(LatchMode::DominantOff);

        // Pulse START while retracted (a0 = true)
        bus.write_di("DI0", true);
        bus.write_di("DI1", false);
        bus.write_di("DI2", true);
        bus.write_di("DI3", false);
        engine.scan(&mut bus, 0.001);
        assert!(engine.k1_energized);
        assert!(bus.read_do("DO0"), "1M1 (A+) should energize at a0");
        assert!(!bus.read_do("DO1"), "1M2 (A-) must stay off");

        // Release START; K1 stays latched
        bus.write_di("DI0", false);
        bus.write_di("DI2", false);
        bus.write_di("DI3", true);
        engine.scan(&mut bus, 0.001);
        assert!(engine.k1_energized);
        assert!(bus.read_do("DO1"), "1M2 (A-) should energize at a1");

        // Press STOP; K1 and solenoids drop immediately
        bus.write_di("DI1", true);
        engine.scan(&mut bus, 0.001);
        assert!(!engine.k1_energized);
        assert!(!bus.read_do("DO0"));
        assert!(!bus.read_do("DO1"));
    }

    #[test]
    fn cascade_abba_switches_groups_without_conflicting_solenoids() {
        let mut bus = MemoryIOBus::new();
        let mut engine = RelayLadderEngine::new(LatchMode::DominantOff);
        engine.cascade_abba_enabled = true;

        // Start at a0=1, b0=1 -> A+
        bus.write_di("DI0", true);
        bus.write_di("DI2", true);
        bus.write_di("DI4", true);
        engine.scan(&mut bus, 0.001);
        assert!(bus.read_do("DO0") && !bus.read_do("DO1"));

        // Reached a1=1, b0=1 -> B+
        bus.write_di("DI0", false);
        bus.write_di("DI2", false);
        bus.write_di("DI3", true);
        engine.scan(&mut bus, 0.001);
        assert!(bus.read_do("DO2") && !bus.read_do("DO3"));

        // Reached b1=1 -> group switches to K2=true, triggers B- (never B+ & B- together)
        bus.write_di("DI4", false);
        bus.write_di("DI5", true);
        engine.scan(&mut bus, 0.001);
        assert!(engine.k2_energized);
        assert!(bus.read_do("DO3") && !bus.read_do("DO2"));
    }

    #[test]
    fn on_delay_timer_accumulates_and_resets_cleanly() {
        let mut ton = OnDelayTimer::new(0.5);
        assert!(!ton.update(true, 0.25));
        assert!(ton.update(true, 0.26));
        assert!(!ton.update(false, 0.01));
        assert_eq!(ton.elapsed_s, 0.0);
    }
}
