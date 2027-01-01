# IEC 61131-3 PLC Roadmap

FluidLab Studio was explicitly designed so a full **IEC 61131-3 PLC & Ladder Logic runtime** can plug into the simulator without touching `crates/fluid-core`.

## Integration Seam

In `crates/control-core`:

- `VirtualIOBus` (`src/io_bus.rs`): typed `DigitalInput`, `DigitalOutput`, `AnalogInput`, `AnalogOutput` read/write methods.
- `ControlEngine` (`src/engine.rs`):
  ```rust
  pub trait ControlEngine {
      fn engine_name(&self) -> &'static str;
      fn scan(&mut self, bus: &mut dyn VirtualIOBus, dt_s: f64);
      fn reset(&mut self);
  }
  ```

## Planned Milestones

1. **New Crate `crates/plc-core` implementing `ControlEngine`**:
   - Deterministic scan cycle: `Read DI/AI → Execute Program → Write DO/AO → Update Scan Watchdog`.
   - Internal memory coil bits (`%M0.0` .. `%M15.7`).
   - IEC Timers: `TON` (ON-delay, prototype already exists in `relay_ladder.rs`), `TOF` (OFF-delay), `TONR` (retentive ON-delay).
   - IEC Counters: `CTU`, `CTD`, `CTUD`.
2. **Instruction Set & Formats**:
   - JSON AST for visual Ladder Logic Diagram (`LLD`) rungs matching UNIT-5 LOGO! labs (`I1..I8`, `Q1..Q8`, `SF001`, `T001`, `C001`).
   - Structured Text (`ST`) subset parser (`IF/THEN/ELSE`, `AND/OR/NOT`, assignments).
3. **UI Integration**:
   - Add a **PLC Mode** selector inside `SimLabView` toggling between `RelayLadderEngine` and `IecPlcEngine`.
   - Live power-rail highlight showing energized contacts, coils, elapsed timer `ET`, and counter `CV`.
