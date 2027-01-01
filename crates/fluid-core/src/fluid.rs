use serde::{Deserialize, Serialize};

/// Fluid medium modelled by the lumped-parameter solver.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "snake_case")]
pub enum FluidMedium {
    /// Compressed air (compressible, ISO 5599 / ISO 4414)
    PneumaticAir,
    /// Mineral or synthetic hydraulic oil (near-incompressible, ISO 3448 / ISO 4413)
    HydraulicOil,
}

/// Standard ISO 3448 / BIS IS 9466 viscosity grades at 40 °C.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
pub enum IsoVgGrade {
    Vg10,
    Vg22,
    Vg32,
    Vg46,
    Vg68,
    Vg100,
    Vg150,
}

impl IsoVgGrade {
    /// Midpoint kinematic viscosity in cSt (mm^2/s) at 40 °C.
    pub fn midpoint_cst(self) -> f64 {
        match self {
            IsoVgGrade::Vg10 => 10.0,
            IsoVgGrade::Vg22 => 22.0,
            IsoVgGrade::Vg32 => 32.0,
            IsoVgGrade::Vg46 => 46.0,
            IsoVgGrade::Vg68 => 68.0,
            IsoVgGrade::Vg100 => 100.0,
            IsoVgGrade::Vg150 => 150.0,
        }
    }

    /// Tolerance band (+/- 10%) per ISO 3448 / IS 9466.
    pub fn range_cst(self) -> (f64, f64) {
        let mid = self.midpoint_cst();
        (mid * 0.9, mid * 1.1)
    }

    pub fn label(self) -> &'static str {
        match self {
            IsoVgGrade::Vg10 => "ISO VG 10",
            IsoVgGrade::Vg22 => "ISO VG 22",
            IsoVgGrade::Vg32 => "ISO VG 32",
            IsoVgGrade::Vg46 => "ISO VG 46",
            IsoVgGrade::Vg68 => "ISO VG 68",
            IsoVgGrade::Vg100 => "ISO VG 100",
            IsoVgGrade::Vg150 => "ISO VG 150",
        }
    }
}

/// Physical fluid properties used in orifice, pipe-loss, and bulk-modulus calculations.
#[derive(Debug, Clone, Copy, Serialize, Deserialize)]
pub struct FluidProperties {
    pub medium: FluidMedium,
    /// Density in kg/m^3
    pub density_kg_m3: f64,
    /// Dynamic viscosity in Pa·s
    pub dynamic_viscosity_pa_s: f64,
    /// Effective bulk modulus in Pa (for liquids; gas uses polytropic P * gamma)
    pub bulk_modulus_pa: f64,
    /// Orifice discharge coefficient (typical sharp-edge 0.62 - 0.80)
    pub discharge_coeff: f64,
    /// Operating temperature in °C
    pub temperature_c: f64,
    /// Vapor pressure in bar absolute (cavitation check for hydraulics)
    pub vapor_pressure_bar: f64,
}

impl FluidProperties {
    pub fn compressed_air() -> Self {
        Self {
            medium: FluidMedium::PneumaticAir,
            density_kg_m3: 1.225, // ambient base; solver scales with absolute pressure
            dynamic_viscosity_pa_s: 1.81e-5,
            bulk_modulus_pa: 1.4e5, // atmospheric adiabatic baseline
            discharge_coeff: 0.72,
            temperature_c: 20.0,
            vapor_pressure_bar: 0.0,
        }
    }

    pub fn hydraulic_oil(grade: IsoVgGrade) -> Self {
        let density = 870.0;
        let nu_m2_s = grade.midpoint_cst() * 1e-6;
        Self {
            medium: FluidMedium::HydraulicOil,
            density_kg_m3: density,
            dynamic_viscosity_pa_s: density * nu_m2_s,
            bulk_modulus_pa: 1.45e9,
            discharge_coeff: 0.65,
            temperature_c: 40.0,
            vapor_pressure_bar: 0.05,
        }
    }

    /// Kinematic viscosity in cSt (mm^2/s).
    pub fn kinematic_viscosity_cst(&self) -> f64 {
        (self.dynamic_viscosity_pa_s / self.density_kg_m3) * 1e6
    }

    /// Reynolds number for circular pipe flow.
    pub fn reynolds_number(&self, velocity_m_s: f64, diameter_m: f64) -> f64 {
        if self.dynamic_viscosity_pa_s <= 0.0 {
            return 0.0;
        }
        self.density_kg_m3 * velocity_m_s.abs() * diameter_m / self.dynamic_viscosity_pa_s
    }

    /// Laminar Hagen-Poiseuille pressure drop (bar) for a given length and flow.
    pub fn laminar_pressure_drop_bar(&self, length_m: f64, diameter_m: f64, flow_m3_s: f64) -> f64 {
        let dp_pa = 128.0 * self.dynamic_viscosity_pa_s * length_m * flow_m3_s.abs()
            / (std::f64::consts::PI * diameter_m.powi(4));
        dp_pa * 1e-5
    }

    /// Turbulent or laminar flow regime label.
    pub fn flow_regime(reynolds: f64) -> &'static str {
        if reynolds < 2000.0 {
            "Laminar"
        } else if reynolds <= 4000.0 {
            "Transitional"
        } else {
            "Turbulent"
        }
    }

    /// Orifice volumetric flow rate (m^3/s) using signed square-root law.
    pub fn orifice_flow_m3_s(&self, area_m2: f64, dp_bar: f64, supply_abs_bar: f64) -> f64 {
        if area_m2 <= 0.0 || dp_bar.abs() < 1e-9 {
            return 0.0;
        }
        let eff_density = match self.medium {
            FluidMedium::PneumaticAir => self.density_kg_m3 * supply_abs_bar.max(1.0),
            FluidMedium::HydraulicOil => self.density_kg_m3,
        };
        let dp_pa = dp_bar.abs() * 1e5;
        let q = self.discharge_coeff * area_m2 * (2.0 * dp_pa / eff_density).sqrt();
        q.copysign(dp_bar)
    }
}
