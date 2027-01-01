use crate::io_bus::VirtualIOBus;

/// Pluggable control-engine trait.
///
/// Today `RelayLadderEngine` implements deterministic 24V DC relay logic.
/// Future IEC 61131-3 PLC engines (LD scan cycle, TON/TOF/TONR, CTU/CTD,
/// M-bits, Structured Text) can implement this exact trait with zero changes
/// to `fluid-core`.
pub trait ControlEngine {
    fn engine_name(&self) -> &'static str;
    fn scan(&mut self, bus: &mut dyn VirtualIOBus, dt_s: f64);
    fn reset(&mut self);
}
