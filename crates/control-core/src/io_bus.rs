use std::collections::BTreeMap;

use serde::{Deserialize, Serialize};

/// Typed digital input channel (e.g., pushbutton, roller limit switch, magnetic reed switch).
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct DigitalInput {
    pub address: String,
    pub tag: String,
    pub value: bool,
}

/// Typed digital output channel (e.g., relay lamp, valve solenoid 1M1/1M2).
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
pub struct DigitalOutput {
    pub address: String,
    pub tag: String,
    pub value: bool,
}

/// Typed analog input channel (e.g., 0-10V / 4-20mA pressure transducer, linear encoder).
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct AnalogInput {
    pub address: String,
    pub tag: String,
    pub value: f64,
    pub unit: String,
}

/// Typed analog output channel (e.g., proportional valve command 0-10V).
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
pub struct AnalogOutput {
    pub address: String,
    pub tag: String,
    pub value: f64,
    pub unit: String,
}

/// Hardware-abstraction boundary decoupling `fluid-core` from any control solver.
///
/// Both the built-in 24V DC relay ladder engine and a future IEC 61131-3 PLC
/// runtime (Ladder, TON/TOF, CTU/CTD, M-bits, Structured Text) communicate
/// with fluid actuators strictly through this trait.
pub trait VirtualIOBus {
    fn read_di(&self, address: &str) -> bool;
    fn write_di(&mut self, address: &str, value: bool);
    fn read_do(&self, address: &str) -> bool;
    fn write_do(&mut self, address: &str, value: bool);
    fn read_ai(&self, address: &str) -> f64;
    fn write_ai(&mut self, address: &str, value: f64);
    fn read_ao(&self, address: &str) -> f64;
    fn write_ao(&mut self, address: &str, value: f64);
    fn snapshot(&self) -> IoSnapshot;
}

#[derive(Debug, Clone, Default, Serialize, Deserialize)]
pub struct IoSnapshot {
    pub digital_inputs: BTreeMap<String, bool>,
    pub digital_outputs: BTreeMap<String, bool>,
    pub analog_inputs: BTreeMap<String, f64>,
    pub analog_outputs: BTreeMap<String, f64>,
}

/// In-memory deterministic I/O bus image used for simulation & unit tests.
#[derive(Debug, Clone, Default)]
pub struct MemoryIOBus {
    di: BTreeMap<String, bool>,
    dout: BTreeMap<String, bool>,
    ai: BTreeMap<String, f64>,
    ao: BTreeMap<String, f64>,
}

impl MemoryIOBus {
    pub fn new() -> Self {
        Self::default()
    }
}

impl VirtualIOBus for MemoryIOBus {
    fn read_di(&self, address: &str) -> bool {
        self.di.get(address).copied().unwrap_or(false)
    }

    fn write_di(&mut self, address: &str, value: bool) {
        self.di.insert(address.to_string(), value);
    }

    fn read_do(&self, address: &str) -> bool {
        self.dout.get(address).copied().unwrap_or(false)
    }

    fn write_do(&mut self, address: &str, value: bool) {
        self.dout.insert(address.to_string(), value);
    }

    fn read_ai(&self, address: &str) -> f64 {
        self.ai.get(address).copied().unwrap_or(0.0)
    }

    fn write_ai(&mut self, address: &str, value: f64) {
        self.ai.insert(address.to_string(), value);
    }

    fn read_ao(&self, address: &str) -> f64 {
        self.ao.get(address).copied().unwrap_or(0.0)
    }

    fn write_ao(&mut self, address: &str, value: f64) {
        self.ao.insert(address.to_string(), value);
    }

    fn snapshot(&self) -> IoSnapshot {
        IoSnapshot {
            digital_inputs: self.di.clone(),
            digital_outputs: self.dout.clone(),
            analog_inputs: self.ai.clone(),
            analog_outputs: self.ao.clone(),
        }
    }
}
