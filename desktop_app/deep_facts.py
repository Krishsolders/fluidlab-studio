"""
Deep Engineering Handbook Facts, Standards Tables, Unit Conversions & Real Numbers
across ALL 5 levels (extra rich on Level 1 through Level 5!).
"""

from __future__ import annotations

from typing import Any

DEEP_FACTS: dict[str, dict[str, Any]] = {
    "l1-m1": {
        "title": "Deep Reference — Pressure Units, Typical Pressures & Energy Density",
        "facts": [
            "1 bar = 100 kPa = 0.1 MPa = 14.504 psi = 1.0197 kgf/cm² = 750.06 mmHg = 10.197 m of water head.",
            "Typical Pneumatic Shop Air: 6.0 bar (0.6 MPa). Industrial Hydraulics: 140–210 bar. Excavators & Presses: 250–350 bar. Ultra-high waterjet cutting: 3,000–4,000 bar!",
            "Power-to-Weight Champion: A 10 kW hydraulic motor is roughly the size of a coffee mug (~3 kg); an equal 10 kW electric motor weighs ~65–80 kg!",
            "Hydraulic Oil Bulk Modulus: β ≈ 1.4–1.8 GPa → oil compresses only ~0.5% per 100 bar (about 14,000× stiffer than atmospheric air!).",
            "Force Ratio Reminder: For a standard cylinder where d = 0.5·D, piston cap area is 1.33× larger than annular area → extends 1.33× stronger, retracts 1.33× faster!",
            "Absolute vs. Gauge Pressure: P_abs = P_gauge + 1.013 bar. Vacuum gauges read below atmospheric (e.g., −0.8 bar gauge ≈ 0.21 bar abs).",
            "Atmospheric Sea-Level Density: Dry air ρ = 1.225 kg/m³ at 15 °C; Hydraulic mineral oil ρ = 850–890 kg/m³ (SG ≈ 0.87).",
        ],
        "mini_table": {
            "headers": ["Unit", "Equals 1 bar", "Where Used"],
            "rows": [
                ["Pascal (Pa)", "100,000 Pa", "SI physics equations"],
                ["MPa", "0.1 MPa", "High-pressure hydraulic specs (ISO)"],
                ["psi", "14.50 psi", "US/aerospace gauges"],
                ["kgf/cm²", "1.02 kgf/cm²", "Older Indian workshop gauges"],
                ["mmHg (Torr)", "750 mmHg", "Vacuum & compressor intake"],
            ],
        },
    },
    "l1-m2": {
        "title": "Deep Reference — Pipe Velocity Limits, Orifices & Pump Power Losses",
        "facts": [
            "ISO 4413 Recommended Hydraulic Line Velocities: Suction line 0.6–1.2 m/s (prevents cavitation!), Return line 2.0–3.0 m/s, Pressure line 3.0–6.0 m/s.",
            "Rule of Thumb for Power Loss: Every 10 bar of wasted pressure drop at 60 L/min turns EXACTLY 1.0 kW of electricity straight into oil heat!",
            "Sharp-edged orifice discharge coefficient C_d ≈ 0.61–0.65; rounded nozzle C_d ≈ 0.92–0.98.",
            "Pump Volumetric Efficiency (η_v): External Gear 82–90%, Balanced Vane 85–92%, Axial Piston 92–97%.",
            "Pump Mechanical Efficiency (η_m): Typically 85–94% (losses come from bearing drag, shaft seals & fluid shear).",
            "Standard 4-Pole Indian 50 Hz AC Induction Motor runs at ~1,440–1,460 RPM (synchronous 1,500 RPM).",
            "Reservoir Sizing Rule: Hydraulic oil tank volume ≈ 3× to 5× the pump flow rate per minute (e.g., 20 L/min pump → 60–100 L tank) to allow cooling & air release!",
        ],
    },
    "l1-m3": {
        "title": "Deep Reference — Viscosity Conversions, ISO 4406 Cleanliness & Oil Additives",
        "facts": [
            "Kinematic viscosity: 1 cSt (centistoke) = 1 mm²/s = 10⁻⁶ m²/s. Dynamic viscosity: 1 cP (centipoise) = 1 mPa·s = 10⁻³ Pa·s.",
            "For oil of SG = 0.87: Dynamic viscosity (cP) = 0.87 × Kinematic viscosity (cSt).",
            "Viscosity Index (VI): Standard mineral oil VI ≈ 95–105; high-VI synthetic hydraulics VI ≈ 140–180 (much safer across hot summers & cold mornings).",
            "ISO VG Temperature Rule: Most mineral oils roughly HALVE their viscosity for every +15 °C rise in temperature!",
            "Optimum Oil Operating Temperature: 45–60 °C. Above 65 °C, oil oxidation doubles for every +10 °C (Arrhenius rule) — halving oil life!",
            "ISO 4406 Oil Cleanliness Code (e.g. 18/16/13): Counts particles > 4 μm, > 6 μm, and > 14 μm per mL. Servo valves demand ultra-clean 15/13/10!",
            "Key Hydraulic Oil Additives: Anti-wear (ZDDP), Rust & Oxidation inhibitors (R&O), Anti-foam (silicone), Pour-point depressants, and VI improvers.",
            "Over 75% of all industrial hydraulic component failures trace directly to particulate or water contamination!",
        ],
    },
    "l1-m4": {
        "title": "Deep Reference — ISO 8573-1 Air Purity, Dew Point, Safety & LOTO",
        "facts": [
            "ISO 8573-1 Compressed Air Class format: [Particles : Water Dew Point : Oil], e.g., Class 4.4.3 covers general factory pneumatics.",
            "Free Air Delivered (FAD) vs. Compressed Air: Compressing 7 m³ of free air (1 bar abs) to 7 bar abs shrinks its volume to 1 m³ (Boyle's Law: P₁V₁ = P₂V₂)!",
            "Condensate Shock: A 10 HP compressor running 8 hours in humid Indian monsoon weather produces ~15–25 LITERS of liquid water per day inside the tank!",
            "Common Air Dryers: Refrigerated dryer (+3 °C pressure dew point — standard shops), Adsorption/Desiccant dryer (−40 °C dew point — pharma/paint/outdoor winter).",
            "ISO 4414 Noise Limit: Unmuffled pneumatic exhaust ports easily hit 95–110 dBA (hearing damage!). Fit sintered bronze or porous plastic silencers to keep < 80 dBA.",
            "Diesel Effect in Hydraulics: High compression of trapped air bubbles heats oil momentarily past 800 °C — scorching seals black inside cylinders!",
            "Mandatory LOTO Checklist: (1) Stop motor/compressor, (2) Lock shut-off valve, (3) Dump residual pressure & verify gauges read 0 bar, (4) Support heavy hanging loads mechanically.",
        ],
    },
    "l2-m1": {
        "title": "Deep Reference — ISO 5599 / ISO 1219 Port Rules & Valve Ratings",
        "facts": [
            "ISO 5599 Pneumatic Numbering Logic: 1 = Supply, Even numbers (2, 4, 6) = Working outputs, Odd numbers (3, 5, 7) = Exhaust, Two-digit (12, 14) = Pilots connecting 1→2 or 1→4!",
            "Spool Lap Types: Negative lap (slight leak, fast proportional control), Zero lap (servo valves, dead-band ≈ 0), Positive/Overlap lap (industrial DCVs — zero creep when centered!).",
            "Hydraulic valve size CETOP 3 (NG6) handles up to ~60–80 L/min @ 315 bar; CETOP 5 (NG10) handles up to ~120 L/min.",
            "Typical pneumatic 5/2 valve switching time: 12–25 ms; life expectancy: 20–50 million cycles with clean ISO 8573 air!",
        ],
    },
    "l2-m2": {
        "title": "Deep Reference — Pumps, Compressors, Seal Materials & Actuators",
        "facts": [
            "Compressor Guide: Reciprocating Piston (up to 10 bar single-stage, 35+ bar multi-stage), Rotary Screw (continuous pulse-free industrial plants, 7–13 bar), Centrifugal/Blower (huge flow, low pressure < 2 bar).",
            "Common Seal Materials: NBR/Nitrile (standard mineral oil, −30 to +100 °C), Viton/FKM (high temp +180 °C & synthetics), PTFE (ultra-low friction, high speed), Polyurethane (heavy rod wipers).",
            "Standard ISO 15552 Pneumatic Cylinder Bores: 32, 40, 50, 63, 80, 100, 125, 160, 200, 250 mm.",
            "Rack-and-Pinion Rotary Actuators deliver constant torque across 90°, 180°, or 360° swing angles (ideal for valve turning & pick-and-place indexing).",
        ],
    },
    "l2-m3": {
        "title": "Deep Reference — Check Valve Ratios, Logic & Time-Delay Details",
        "facts": [
            "Pilot-to-Open Check Valve Area Ratio: Typically 3:1 to 4:1 — meaning 50 bar pilot pressure unlocks a 150–200 bar trapped vertical load!",
            "Mounting a Quick Exhaust Valve (QEV) directly onto a cylinder port can increase return speed by 40–100% by bypassing long return tubing.",
            "Dual-Pressure (AND) vs. Two-Hand Safety Module: Real ISO 13851 (EN 574) Type III two-hand control also requires BOTH buttons pressed within 0.5 seconds (anti-tie-down!).",
        ],
    },
    "l2-m4": {
        "title": "Deep Reference — Relief Override, Accumulators & Servo/Proportional Specs",
        "facts": [
            "Direct-acting relief valve override ≈ 15–30% above cracking pressure; pilot-operated (compound) relief override is only 3–5%!",
            "Never adjust a safety relief valve higher than pump/hose working pressure rating (typical safety factor: burst pressure = 4 × working pressure!).",
            "Electro-hydraulic Servo Valve natural frequency: 50–150 Hz with hysteresis < 0.2%. Proportional valve: 5–20 Hz, hysteresis 1–3%, 5× cheaper & much more dirt-tolerant!",
        ],
    },
    "l3-m1": {
        "title": "Deep Reference — Speed Control Efficiency & Heat Facts",
        "facts": [
            "Meter-out on hydraulic rod-end creates INTENSIFIED pressure if load pushes with supply: P_intensified = (P_supply × A_cap + F_load) / A_ann — always check rod-seal rating!",
            "Bleed-off efficiency wins when load is steady & never overrunning (e.g., constant-force lathe feed).",
            "In pneumatics, typical piston speed is 0.1–1.5 m/s (impact cylinders hit 5–10 m/s for piercing/riveting!).",
        ],
    },
    "l3-m2": {
        "title": "Deep Reference — Pilot Lines & Valve Island Best Practices",
        "facts": [
            "Keep main power tubing short (< 1.5 m where possible) and mount valves close to cylinders to minimize 'dead volume' compressed air waste.",
            "Air leaks waste 20–30% of factory compressor electricity! A single 3 mm air leak at 6 bar costs ~2.5 kW continuously (≈ ₹1.5–2 Lakh/year!).",
        ],
    },
    "l3-m3": {
        "title": "Deep Reference — Sequencing, Counterbalance & Hi-Lo Press Numbers",
        "facts": [
            "Set counterbalance valve cracking pressure to ~1.3 × the static pressure created by the maximum hanging load so it never drifts or chatters.",
            "A hi-lo press circuit can shrink electric motor size by 50–70% compared to one giant high-pressure pump sized for rapid approach speed!",
        ],
    },
    "l3-m4": {
        "title": "Deep Reference — Synchronization Accuracy Comparison",
        "facts": [
            "Pure parallel tee (no compensation): ±10–50% error (fails under unequal loads!).",
            "Gear-type rotary flow divider: ±2–5% error (cheap, rugged for dump gates & lifts).",
            "Closed-loop proportional/servo valves with linear glass scales: ±0.01–0.05 mm accuracy (CNC press brakes!).",
        ],
    },
    "l4-m1": {
        "title": "Deep Reference — 24V DC Panel Wiring & Safety Categories",
        "facts": [
            "IEC 60204-1 control rail wire colors: +24V DC = Dark Blue, 0V DC = Blue/White stripe, Protective Earth = Green/Yellow, Live AC = Brown/Black.",
            "Mechanical relay bounce time ≈ 5–15 ms; typical rated life ≈ 100k–1M electrical ops (PLCs switch millions of cycles with zero moving contacts!).",
            "Standard 24V DC valve solenoid power: 2–5 W (pneumatic) and 15–30 W (hydraulic).",
        ],
    },
    "l4-m2": {
        "title": "Deep Reference — Sensor Selection (PNP vs NPN & IP Ratings)",
        "facts": [
            "PNP (Sourcing, standard in India/Europe/IEC) connects signal output to +24V when triggered; NPN (Sinking, common in older Japanese machines) pulls to 0V.",
            "IP67 protection rating (standard for factory reed/inductive sensors) means dust-tight and safe under 1 m water immersion for 30 min.",
            "Inductive proximity sensors detect metals only; capacitive detect plastics/liquids/wood; photoelectric detect any opaque/reflective part over meters!",
        ],
    },
    "l4-m3": {
        "title": "Deep Reference — Bistable Valve Power-Loss Safety & Manual Override",
        "facts": [
            "Always look for the tiny manual-override screw/button on solenoid valves — lets commissioning engineers jog cylinders safely with 24V turned off!",
            "Emergency-stop design (ISO 13849) must define the exact safe state (vent, hold, or retract) before choosing SR vs. bistable vs. 5/3 closed center.",
        ],
    },
    "l4-m4": {
        "title": "Deep Reference — Timer & Counter Types in UNIT-5 (Siemens LOGO! / IEC 61131-3)",
        "facts": [
            "TON (On-Delay): Waits PT after IN goes TRUE before turning Q TRUE. Resets immediately if IN drops.",
            "TOF (Off-Delay): Turns Q TRUE immediately when IN turns TRUE; stays ON for PT after IN drops FALSE.",
            "TONR (Retentive On-Delay): Keeps accumulated elapsed time ET across power pauses until an explicit RESET pin fires!",
            "CTU counts rising edges (0→1); CTD counts down from PV to 0; CTUD supports both directions (e.g., warehouse part counter).",
        ],
    },
    "l5-m1": {
        "title": "Deep Reference — All 8 Course Sequences (UNIT-3 & UNIT-5 PDFs) Classified!",
        "facts": [
            "Conflict-FREE (No Cascade needed):  A+ B+ A− B−   and   A+ B+ C+ C− B− A− (Wait: C+C− repeats — split!).",
            "All 8 Extracted Sequences & Minimum Groups:\n"
            "  • A+ B+ A− B−  →  2 balanced halves (simple memory or 2 groups)\n"
            "  • A+ B+ B− A−  →  2 groups: (A+ B+ | B− A−) → 1 reversing valve\n"
            "  • A+ A− B+ B−  →  2 groups: (A+ | A− B+ | B−) → 3 groups (2 valves)\n"
            "  • A+ B+ C+ C− B− A−  →  2 groups: (A+ B+ C+ | C− B− A−) → 1 valve\n"
            "  • A+ B+ B− A− C+ C−  →  3 groups: (A+ B+ | B− A− C+ | C−) → 2 valves\n"
            "  • A+ B+ B− C+ A− C−  →  3 groups: (A+ B+ | B− C+ A− | C−) → 2 valves\n"
            "  • A+ A− B+ B− C+ C−  →  4 groups: (A+ | A− B+ | B− C+ | C−) → 3 valves\n"
            "  • A+ B+ B− C+ C− A−  →  3 groups: (A+ B+ | B− C+ | C− A−) → 2 valves",
        ],
    },
    "l5-m2": {
        "title": "Deep Reference — Cascade vs. Step-Counter vs. PLC",
        "facts": [
            "Cascade (2–3 groups): Fast, cheap, rock-solid pure pneumatics. Drawback: stacked pressure drop at 4+ groups.",
            "Step-Counter / Shift Register (4+ groups): Each step switches full supply directly — zero pressure drop stacking.",
            "Electro-Pneumatic / PLC (any size): Unlimited sequences, timers, counters, SCADA/HMI logging & instant recipe changeover!",
        ],
    },
    "l5-m3": {
        "title": "Deep Reference — Accumulator Safety, Thermal Expansion & Maintenance",
        "facts": [
            "Mandatory Safety Block: Every accumulator requires an isolation shut-off valve, safety relief valve, pressure gauge, and manual bleed-down valve (ISO 4413).",
            "Thermal expansion of trapped oil in a sunlit pipe raises pressure by ~7–10 bar per +1 °C rise — a tiny accumulator prevents ruptured hoses!",
            "Check N₂ pre-charge pressure with a dedicated charging kit during routine 6-month PM (with oil side completely depressurized to 0 bar!).",
        ],
    },
    "l5-m4": {
        "title": "Deep Reference — Industrial PLC Hardware & Analog Scaling",
        "facts": [
            "Standard PLC Analog Signals: 0–10V DC (short cabinet runs) and 4–20 mA current loop (immune to factory noise + detects broken wire at < 4 mA!).",
            "IEC 61131-3 defines 5 languages: Ladder Diagram (LD), Function Block Diagram (FBD), Structured Text (ST), Sequential Function Chart (SFC), and Instruction List (IL, deprecated).",
            "PLC vs. Microcontroller: PLCs have built-in 24V opto-isolation, EMI/noise shielding, wide temp range (0–60 °C), hot-swap racks, and watchdog timers.",
        ],
    },
}
