"""
Deep, self-contained textbook chapter enrichments for all 20 FluidLab Studio modules.
Turns every lesson into a complete, standalone learning resource:
- Clear learning objectives ("By the end of this lesson you'll know...")
- Step-by-step WORKED NUMERICAL EXAMPLE (Given -> Formula -> Solve -> Answer)
- Common Beginner Mistakes & Exam Traps
- Plain-English Glossary of terms used in the chapter
- Memory Tricks / Rules of Thumb
"""

from __future__ import annotations

from typing import Any

CHAPTER_EXTRAS: dict[str, dict[str, Any]] = {
    "l1-m1": {
        "objectives": [
            "Explain the difference between fluid transport and fluid power.",
            "Apply Pascal's Law (P = F / A) to compute cylinder extension & retraction forces.",
            "Understand why hydraulics trades distance for huge force multiplication.",
        ],
        "worked_example": {
            "title": "Sizing a Hydraulic Car-Lift Cylinder",
            "given": "Pump pressure P = 80 bar (8 × 10⁶ Pa), Cylinder bore D = 100 mm (0.10 m), Rod diameter d = 40 mm (0.04 m).",
            "steps": [
                "1. Cap-end area:  A_p = π × D² / 4 = π × (0.10)² / 4 = 0.007854 m²",
                "2. Extension force:  F_ext = P × A_p = 8×10⁶ × 0.007854 = 62,832 N ≈ 62.83 kN (~6.4 tonnes!)",
                "3. Rod area:  A_r = π × (0.04)² / 4 = 0.001257 m²",
                "4. Annular area:  A_ann = A_p − A_r = 0.007854 − 0.001257 = 0.006597 m²",
                "5. Retraction force:  F_ret = P × A_ann = 8×10⁶ × 0.006597 = 52,779 N ≈ 52.78 kN",
            ],
            "answer": "F_ext = 62.83 kN  |  F_ret = 52.78 kN  (Extension is 19% stronger!)",
        },
        "mistakes": [
            "Mixing units! Always convert mm → m and bar → Pa (× 10⁵) before multiplying.",
            "Thinking a pump 'creates' pressure — NO! A pump creates FLOW. Resistance from the load creates pressure!",
        ],
        "glossary": [
            ("Bar", "Metric pressure unit: 1 bar = 100,000 Pa = 0.1 MPa ≈ 14.5 psi."),
            ("Bulk Modulus (β)", "How hard it is to squeeze a liquid. Higher β = stiffer, more precise cylinder."),
            ("Annular Area", "The donut-shaped area around the piston rod (A_p − A_r)."),
        ],
        "rule_of_thumb": "Quick mental check: At 100 bar, a 100 mm bore cylinder pushes ~78.5 kN (~8 tonnes).",
    },
    "l1-m2": {
        "objectives": [
            "Use Q = A × v to calculate safe fluid velocity in hydraulic suction & pressure lines.",
            "Connect orifice pressure drop ΔP with flow rate Q and valve heating loss.",
            "Compute overall pump efficiency from volumetric and mechanical efficiencies.",
        ],
        "worked_example": {
            "title": "Finding Pipe Velocity & Pump Power",
            "given": "Flow rate Q = 30 L/min, Pipe ID = 12 mm (0.012 m), Pump pressure P = 140 bar, η_v = 0.92, η_m = 0.88.",
            "steps": [
                "1. Convert flow:  Q = 30 / 60,000 = 5.0 × 10⁻⁴ m³/s",
                "2. Pipe area:  A = π × (0.012)² / 4 = 1.131 × 10⁻⁴ m²",
                "3. Velocity:  v = Q / A = 5.0×10⁻⁴ / 1.131×10⁻⁴ = 4.42 m/s (safe! < 6 m/s)",
                "4. Hydraulic output power:  P_hyd = (P_bar × Q_Lpm) / 600 = (140 × 30) / 600 = 7.0 kW",
                "5. Overall efficiency:  η_o = 0.92 × 0.88 = 0.81 (81%)  →  Input motor power = 7.0 / 0.81 = 8.64 kW",
            ],
            "answer": "Pipe velocity = 4.42 m/s  |  Required electric motor ≈ 8.64 kW",
        },
        "mistakes": [
            "Forgetting to divide L/min by 60,000 to get m³/s!",
            "Assuming halving pipe diameter doubles velocity — it actually QUADRUPLES velocity (d²)!",
        ],
        "glossary": [
            ("Orifice", "A narrow opening inside a valve or restrictor that controls flow rate."),
            ("Volumetric Efficiency (η_v)", "Actual flow ÷ theoretical flow (drops due to internal oil leakage)."),
            ("Discharge Coeff (C_d)", "Correction factor (~0.62–0.75) for sharp edges & friction in an orifice."),
        ],
        "rule_of_thumb": "ISO 4413 pipe speed limits: Suction ≤ 1.2 m/s  |  Return ≤ 3 m/s  |  Pressure ≤ 6 m/s.",
    },
    "l1-m3": {
        "objectives": [
            "Distinguish dynamic viscosity μ (Pa·s) from kinematic viscosity ν (cSt / mm²/s).",
            "Predict laminar vs. turbulent flow using Reynolds number (Re).",
            "Select the right ISO VG oil grade (IS 9466) for Indian ambient and industrial conditions.",
        ],
        "worked_example": {
            "title": "Is Flow Laminar or Turbulent?",
            "given": "ISO VG 46 oil (ν = 46 cSt = 46 × 10⁻⁶ m²/s) flowing at v = 3.2 m/s through D = 16 mm (0.016 m) pipe.",
            "steps": [
                "1. Formula:  Re = (v × D) / ν",
                "2. Substitute:  Re = (3.2 × 0.016) / (46 × 10⁻⁶) = 0.0512 / 0.000046 = 1,113",
                "3. Compare with threshold:  1,113 < 2,000  →  Smooth LAMINAR flow!",
                "4. What if oil overheats to 80 °C (ν drops to ~10 cSt)?  Re = 0.0512 / 10×10⁻⁶ = 5,120 → TURBULENT!",
            ],
            "answer": "At 40 °C: Re = 1,113 (Laminar ✅).  If overheated to 80 °C: Re = 5,120 (Turbulent ⚠️).",
        },
        "mistakes": [
            "Confusing cSt with Pa·s — remember 1 cSt = 1 mm²/s = 10⁻⁶ m²/s!",
            "Thinking higher viscosity is always better — too thick oil causes sluggish response and pump cavitation at cold startup.",
        ],
        "glossary": [
            ("Viscosity Index (VI)", "How stable oil thickness stays as temperature rises. Higher VI = better."),
            ("ISO VG Grade", "Midpoint kinematic viscosity in cSt measured at exactly 40 °C (±10%)."),
            ("Laminar Flow", "Smooth parallel fluid layers sliding neatly without swirling eddies (Re < 2000)."),
        ],
        "rule_of_thumb": "In India (25–45 °C workshop ambient), ISO VG 46 works for 80% of industrial hydraulic systems.",
    },
    "l1-m4": {
        "objectives": [
            "Identify the role of Filter, Regulator, and Lubricator (FRL) in compressed air prep.",
            "Differentiate pump cavitation from aeration and state how to prevent both.",
            "Apply mandatory ISO 4413 (hydraulic) and ISO 4414 (pneumatic) lockout safety practices.",
        ],
        "worked_example": {
            "title": "Why You Never Inspect a Hydraulic Leak with Bare Hands",
            "given": "A tiny 0.2 mm pinhole leak on a 200 bar hydraulic hose.",
            "steps": [
                "1. Exit jet velocity:  v ≈ √(2 × ΔP / ρ) = √(2 × 2×10⁷ / 870) ≈ 214 m/s (over 770 km/h!)",
                "2. That jet slices straight through skin & gloves, causing life-threatening fluid injection injury.",
                "3. Always depressurize & lock out (LOTO), then sweep with a piece of cardboard — NEVER fingers!",
            ],
            "answer": "Use cardboard + LOTO isolation every single time under ISO 4413.",
        },
        "mistakes": [
            "Skipping the air dryer/filter — water condensate rusts spool valves inside a month!",
            "Using an oil lubricator on food/pharma lines or modern pre-lubricated ISO cylinders (washes out factory grease!).",
        ],
        "glossary": [
            ("FRL Unit", "Filter (removes water/dust), Regulator (steady pressure), Lubricator (optional oil mist)."),
            ("Cavitation", "Vapor bubbles forming when suction pressure drops below vapor pressure, then imploding on steel."),
            ("LOTO", "Lock-Out / Tag-Out: mechanically locking the shut-off & dump valve before maintenance."),
        ],
        "rule_of_thumb": "Whining 'gravel-in-a-blender' pump sound = cavitation! Check clogged suction strainer & oil level first.",
    },
    "l2-m1": {
        "objectives": [
            "Read any 3/2, 4/2, 5/2, or 5/3 DCV symbol instantly (ports, boxes, flow arrows, pilots).",
            "Translate fluently between ISO 5599 pneumatic numbers (1–5, 12, 14) and ISO 1219 hydraulic letters (P, T, A, B, X, Y).",
            "Choose the right 4/3 neutral center position (Closed, Open, Tandem, Float).",
        ],
        "worked_example": {
            "title": "Decoding a 5/2 Valve Port Map",
            "given": "Valve label: '5/2 Double-Pilot Bistable Valve (ISO 5599)'.",
            "steps": [
                "1. First number '5' = five main working ports (1 supply, 2 & 4 working, 3 & 5 exhaust).",
                "2. Second number '2' = two switching boxes (Extend box & Retract box).",
                "3. Pilot 14 pushes air from 1→4 (extends cylinder A) while venting 2→3.",
                "4. Pilot 12 pushes air from 1→2 (retracts cylinder A) while venting 4→5.",
            ],
            "answer": "Think: 1→4 = '14' extends!  1→2 = '12' retracts!  (Super easy memory trick!)",
        },
        "mistakes": [
            "Connecting exhaust ports 3 & 5 directly to air supply or plugging them (traps air so cylinder stalls!).",
            "Using Closed Center with a fixed-displacement hydraulic pump without a relief/unloading path (overheats fast!).",
        ],
        "glossary": [
            ("Spool", "The precision-ground sliding metal rod inside a DCV that opens/closes internal passages."),
            ("Bistable", "No return spring — stays in its last switched position even after pilot signal turns off."),
            ("Tandem Center", "Connects P→T (unloads pump) while locking A & B (holds cylinder steady!)."),
        ],
        "rule_of_thumb": "Memory hack: Pilot '14' connects 1→4! Pilot '12' connects 1→2! Odd = supply/exhaust, Even = working.",
    },
    "l2-m2": {
        "objectives": [
            "Compare Gear, Balanced Vane, and Axial Piston pumps by pressure, cost, noise, and efficiency.",
            "Calculate theoretical pump flow Q = V_d × n / 1000 and torque T = V_d × ΔP / (20π).",
            "Identify special cylinders: Tandem, Through-rod, Telescopic, Rodless, and Rack-and-Pinion rotary.",
        ],
        "worked_example": {
            "title": "Sizing a Gear Pump Output",
            "given": "Pump displacement V_d = 20 cm³/rev driven at n = 1,450 RPM (standard 4-pole 50 Hz Indian motor), η_v = 0.90.",
            "steps": [
                "1. Theoretical flow:  Q_th = (V_d × n) / 1000 = (20 × 1,450) / 1000 = 29.0 L/min",
                "2. Actual delivered flow:  Q_act = Q_th × η_v = 29.0 × 0.90 = 26.1 L/min",
            ],
            "answer": "Delivers 26.1 L/min actual flow at 1,450 RPM.",
        },
        "mistakes": [
            "Dead-heading a positive-displacement pump against a blocked valve without a relief valve — bursts hoses or snaps shafts!",
            "Thinking a centrifugal fan/impeller pump works for high-pressure hydraulics — it slips backward under pressure!",
        ],
        "glossary": [
            ("Displacement (V_d)", "Exact volume of oil pushed out during ONE full shaft revolution (cm³/rev)."),
            ("Cushioning", "Built-in restriction near cylinder stroke ends that slows the piston smoothly without banging."),
            ("Telescopic Cylinder", "Nested multi-stage tubes (like dump trucks) giving long stroke from a short body."),
        ],
        "rule_of_thumb": "Need > 250 bar or variable flow? Pick Axial Piston! Low cost & tough? External Gear!",
    },
    "l2-m3": {
        "objectives": [
            "Use Check & Pilot-Operated Check valves for zero-leakage vertical load holding.",
            "Build pneumatic OR (Shuttle) and AND (Dual-Pressure) interlock logic circuits.",
            "Explain why mounting a Quick Exhaust Valve directly at the cylinder boosts return speed.",
        ],
        "worked_example": {
            "title": "Two-Hand Safety Punch Press Logic",
            "given": "Operator must press Left palm button (1S1) AND Right palm button (1S2) simultaneously.",
            "steps": [
                "1. Wire 1S1 output → port 1 of Dual-Pressure (AND) valve.",
                "2. Wire 1S2 output → port 1' of Dual-Pressure (AND) valve.",
                "3. Output port 2 feeds pilot 14 of main 5/2 valve — fires ONLY if both 1S1 and 1S2 are pressurized!",
            ],
            "answer": "Releasing either hand stops pilot 14 immediately — fingers stay out of the die!",
        },
        "mistakes": [
            "Using a Shuttle (OR) valve for two-hand safety — catastrophic mistake! Pressing just ONE hand would fire the press!",
            "Fitting a Quick Exhaust Valve WITHOUT a muffler/silencer — exceeds safe workplace noise (> 95 dBA)!",
        ],
        "glossary": [
            ("Cracking Pressure", "Minimum inlet pressure needed to push a check-valve spring open (0.1–5 bar)."),
            ("Pilot Check (POC)", "Check valve with an extra X pilot pin that pushes the ball off its seat to allow reverse flow."),
            ("Time-Delay Valve", "Combo of one-way throttle + mini air tank + 3/2 pilot valve."),
        ],
        "rule_of_thumb": "Shuttle = 'Either/OR'. Dual-Pressure = 'Both/AND'. Quick Exhaust = 'Dump air right at the cylinder!'.",
    },
    "l2-m4": {
        "objectives": [
            "Distinguish Relief (NC, internal drain), Reducing (NO, external drain), Sequence, and Counterbalance valves.",
            "Explain how bladder accumulators store energy and apply the N₂ pre-charge safety rule.",
            "Contrast Servo Valves (high precision) with Proportional Valves (rugged industrial workhorse).",
        ],
        "worked_example": {
            "title": "Picking Nitrogen Pre-Charge Pressure",
            "given": "Hydraulic clamping circuit operates between p_min = 90 bar and p_max = 150 bar.",
            "steps": [
                "1. Rule:  p₀ = 0.8 to 0.9 × p_min (ensures bladder never bottoms out harshly at p_min).",
                "2. At 0.9 × 90 bar = 81 bar gauge (≈ 82 bar abs).",
                "3. Charge strictly with DRY NITROGEN (N₂) from a pressure-regulated bottle!",
            ],
            "answer": "Pre-charge p₀ ≈ 72 – 81 bar with Dry Nitrogen (N₂) only.",
        },
        "mistakes": [
            "Using oxygen or shop compressed air to charge an accumulator — extreme diesel-explosion danger!",
            "Forgetting the external drain (L/Y) on sequence or reducing valves — back-pressure adds to spring force and locks the valve!",
        ],
        "glossary": [
            ("Relief Valve", "Normally closed safety valve that diverts excess pump flow to tank at p_set."),
            ("Override Pressure", "Gap between cracking pressure (just opens) and full-flow relief pressure."),
            ("Proportional Valve", "Solenoid valve whose spool shifts smoothly in proportion to input current (mA / 0–10V)."),
        ],
        "rule_of_thumb": "Relief = protects the pump (NC, internal drain). Reducing = protects a branch (NO, external drain).",
    },
    "l3-m1": {
        "objectives": [
            "Wire meter-in, meter-out, and bleed-off speed control circuits correctly.",
            "Explain why meter-out prevents stick-slip lunging on compressible pneumatic cylinders.",
            "Know why opening a bleed-off valve slows the cylinder instead of speeding it up.",
        ],
        "worked_example": {
            "title": "Why Check Valve Orientation Matters in Meter-Out",
            "given": "We want to slow down EXTENSION of a double-acting cylinder cleanly.",
            "steps": [
                "1. During extension, air ENTERS port A (cap end) and EXHAUSTS from port B (rod end).",
                "2. Place the one-way flow control valve in the line connected to port B.",
                "3. Point the check-valve symbol so air going IN to port B bypasses freely, while air coming OUT from port B is forced through the needle throttle!",
            ],
            "answer": "Throttle exhaust leaving B → smooth slow extension + full-speed retraction!",
        },
        "mistakes": [
            "Installing the one-way flow control backwards (meters supply instead of exhaust → jerky motion!).",
            "Putting meter-in/out restrictors far away from the cylinder — mount close to cylinder ports to minimize trapped air volume!",
        ],
        "glossary": [
            ("Stick-Slip", "Jerky start-stop cylinder movement when static friction exceeds moving friction."),
            ("Back-Pressure", "Helpful opposing cushion pressure trapped on the exhaust side during meter-out."),
            ("Bleed-Off", "Shunting part of hydraulic pump flow back to tank BEFORE it reaches the cylinder."),
        ],
        "rule_of_thumb": "Pneumatics? Almost always METER-OUT! Constant hydraulic resistive load? Bleed-off saves heat!",
    },
    "l3-m2": {
        "objectives": [
            "Choose between direct pushbutton actuation and indirect pilot-operated actuation.",
            "Size pilot supply lines and understand switching pressure thresholds (1.5–2 bar air).",
        ],
        "worked_example": {
            "title": "Direct vs. Indirect on a 63 mm Bore Cylinder",
            "given": "A 63 mm cylinder sits 12 m from the operator console.",
            "steps": [
                "1. Direct control pushes full cylinder air down 12 m of skinny tube → huge pressure drop & slow motion!",
                "2. Indirect control mounts the main 5/2 valve right on the cylinder, fed by a short thick air header.",
                "3. Thin 4 mm pilot lines from the operator console only need tiny puffs of air to shift the spool in < 20 ms!",
            ],
            "answer": "Indirect actuation gives snappy speed, lighter button force, and easy logic expansion.",
        },
        "mistakes": [
            "Running long small-diameter hoses directly from panel buttons to large (> 32 mm) cylinders.",
        ],
        "glossary": [
            ("Pilot Signal", "A tiny low-flow control pressure (port 14/12 or X/Y) that switches a larger main valve."),
            ("Valve Island", "Compact manifold grouping many pilot- or solenoid-operated valves beside the machine."),
        ],
        "rule_of_thumb": "Bore > 32 mm or hose > 3 m? Use indirect pilot (or solenoid) control!",
    },
    "l3-m3": {
        "objectives": [
            "Calculate speed gain and force reduction of a hydraulic regenerative (differential) cylinder.",
            "Trace a clamping-then-drilling pressure-sequencing circuit and hi-lo unloading press.",
            "Explain how counterbalance valves prevent vertical load runaway.",
        ],
        "worked_example": {
            "title": "Regenerative Circuit Speed Boost",
            "given": "Pump Q = 20 L/min, Cylinder bore D = 80 mm (A_p = 50.27 cm²), Rod d = 56 mm (A_r = 24.63 cm²).",
            "steps": [
                "1. Normal extend speed:  v_norm = Q / A_p = (20/60000) / 50.27×10⁻⁴ = 0.066 m/s (66 mm/s)",
                "2. Regenerative speed:  v_regen = Q / A_r = (20/60000) / 24.63×10⁻⁴ = 0.135 m/s (135 mm/s — > 2× faster!)",
                "3. Notice force also drops to F = P × A_r (~half) — great for rapid empty approach, then switch to full bore to press!",
            ],
            "answer": "Over 2× faster approach speed using the exact same pump!",
        },
        "mistakes": [
            "Trying to press heavy tonnage while still in regenerative mode (force drops to P × A_rod!).",
            "Leaving out a counterbalance valve on a vertical press ram (hose burst = gravity crash!).",
        ],
        "glossary": [
            ("Regenerative", "Routing exhausted rod-end oil straight back into the cap-end to multiply speed."),
            ("Sequence Valve", "Stays closed until primary cylinder reaches clamping pressure, then opens to Cylinder 2."),
            ("Hi-Lo Circuit", "Big low-pressure pump (fast approach) + tiny high-pressure pump (heavy pressing)."),
        ],
        "rule_of_thumb": "Best regenerative ratio is A_p ≈ 2 × A_r → gives equal extend & retract speeds!",
    },
    "l3-m4": {
        "objectives": [
            "Explain why parallel cylinders drift apart when loads differ slightly.",
            "Verify the matched-area equation for series hydraulic synchronization.",
        ],
        "worked_example": {
            "title": "Series Synchronization Matched Bore Check",
            "given": "Cylinder 1 has bore D₁ = 100 mm, rod d₁ = 60 mm. What bore D₂ keeps Cylinder 2 moving identically?",
            "steps": [
                "1. Equal volume requires:  A₁(annular) = A₂(cap)",
                "2. D₂² = D₁² − d₁² = 100² − 60² = 10,000 − 3,600 = 6,400",
                "3. D₂ = √6,400 = 80 mm!",
            ],
            "answer": "Choose Cylinder 2 bore = 80 mm (or use a double-rod Cylinder 1 with identical bores).",
        },
        "mistakes": [
            "Expecting two identical cylinders tee'd in parallel to lift a heavy unbalanced table level — fluid ALWAYS takes the lighter path!",
        ],
        "glossary": [
            ("Flow Divider", "Gear or spool device splitting one inlet flow into two equal outputs regardless of load."),
            ("Double-Rod Cylinder", "Rod sticks out both ends → equal area A_p − A_r on both sides."),
        ],
        "rule_of_thumb": "Need ±0.02 mm press-brake accuracy? Use linear encoders + dual proportional servo valves!",
    },
    "l4-m1": {
        "objectives": [
            "Trace +24V DC control rungs using NO/NC pushbuttons and relay K1.",
            "Compare Dominant-OFF vs. Dominant-ON seal-in latching using Boolean logic.",
            "Understand why industrial panels standardize on 24V DC SELV.",
        ],
        "worked_example": {
            "title": "Testing Dominant-OFF Safety Truth Table",
            "given": "Equation: K1 = (NOT STOP) AND (START OR K1_prev).",
            "steps": [
                "1. Tap START=1, STOP=0, K1_prev=0  →  1 AND (1 OR 0) = 1  (Turns ON!)",
                "2. Release START=0, STOP=0, K1_prev=1  →  1 AND (0 OR 1) = 1  (Stays LATCHED!)",
                "3. JAMMED START=1, press STOP=1, K1_prev=1  →  0 AND (1 OR 1) = 0  (STOP WINS — drops safely OFF!)",
            ],
            "answer": "Placing NC STOP outside the parallel branch guarantees safe shutdown even if START jams!",
        },
        "mistakes": [
            "Wiring NC STOP inside ONLY the K1 seal-in branch (makes it Dominant-ON — dangerous if START sticks!).",
        ],
        "glossary": [
            ("SELV", "Safety Extra-Low Voltage (24V DC) — shock-safe for operator control panels."),
            ("Seal-In Contact", "An NO contact of relay K1 wired in parallel with START so K1 keeps itself energized."),
            ("NO / NC", "Normally Open (makes when pressed/energized) vs. Normally Closed (breaks when pressed/energized)."),
        ],
        "rule_of_thumb": "ALWAYS wire STOP (NC) outside the parallel START/K1 loop unless a safety risk study says otherwise!",
    },
    "l4-m2": {
        "objectives": [
            "Memorize IEC 60617 contact numbers (A1–A2, 11–12, 13–14, 67–68).",
            "Choose between mechanical roller limit switches and magnetic reed / Hall-effect sensors.",
            "Protect relay contacts & PLC outputs using flyback diodes.",
        ],
        "worked_example": {
            "title": "Spotting NO vs NC from Terminal Numbers Alone",
            "given": "A relay block shows terminals: A1–A2, 13–14, 21–22, 33–34.",
            "steps": [
                "1. A1–A2 = Relay coil (connect +24V to A1, 0V to A2).",
                "2. Ending in 3–4 (13–14, 33–34) = Normally Open (NO) contacts.",
                "3. Ending in 1–2 (21–22) = Normally Closed (NC) contact.",
            ],
            "answer": "This relay has 1 coil, 2 NO contacts, and 1 NC contact!",
        },
        "mistakes": [
            "Omitting flyback diodes across 24V DC valve solenoids — inductive spikes arc relay contacts and kill PLC transistor outputs!",
        ],
        "glossary": [
            ("Reed Switch", "Tiny magnetic switch clamped in a cylinder slot that detects the piston magnet without touching."),
            ("Flyback Diode", "Reverse-biased diode across a solenoid coil giving inductive current a safe decay path."),
            ("Cross-Reference", "Map under a coil listing every vertical rung where its NO/NC contacts are used."),
        ],
        "rule_of_thumb": "Quick code: x3–x4 = NO (34 = open door).  x1–x2 = NC (12 = closed).  A1–A2 = coil.",
    },
    "l4-m3": {
        "objectives": [
            "Compare Single-Solenoid Spring-Return (SR) vs Double-Solenoid Bistable valves.",
            "Design electrical latching memory when replacing bistable valves with SR valves.",
        ],
        "worked_example": {
            "title": "What Happens During a Sudden Power Cut?",
            "given": "A clamping press uses a spring-return (SR) valve vs a double-solenoid bistable valve.",
            "steps": [
                "1. SR valve loses 24V → internal spring snaps spool home → cylinder retracts (fail-safe for press, drops parts if vertical gripper!).",
                "2. Bistable valve loses 24V → spool stays wherever it was last pushed (keeps gripping part safely during brownout!).",
            ],
            "answer": "Pick SR for fail-safe release; pick Bistable + memory care when holding during blackout is safer.",
        },
        "mistakes": [
            "Pulsing an SR solenoid briefly like a bistable valve — it drops straight back as soon as the pulse ends!",
        ],
        "glossary": [
            ("SR (Spring-Return)", "Single solenoid with return spring; needs continuous holding current to stay shifted."),
            ("Hit-and-Hold", "Smart PWM solenoid driver that uses full voltage to shift, then lowers current to save 70% power."),
        ],
        "rule_of_thumb": "SR = doorbell button (needs electrical latch). Bistable = wall light switch (mechanical memory!).",
    },
    "l4-m4": {
        "objectives": [
            "Differentiate TON (ON-delay), TOF (OFF-delay), and TONR (retentive) timers.",
            "Combine a TON dwell timer with a CTU batch counter in electro-pneumatic automation.",
        ],
        "worked_example": {
            "title": "3-Cycle Heat-Stake Press with 5 s Dwell",
            "given": "Press extends (A+), waits 5 s (TON T1), retracts (A−), stops automatically after 3 parts (CTU C1).",
            "steps": [
                "1. START latches K1. At a0 (and C1 done = 0), energize 1M1 (A+).",
                "2. At a1, start TON T1 (PT = 5.0 s). When T1.Q = 1, energize 1M2 (A−).",
                "3. Each rising edge of a1 pulses CTU C1. When C1.CV reaches 3, C1.Q opens K1's rung → stops cleanly!",
            ],
            "answer": "Repeats exact 5-second heat-stake dwell 3 times, then halts safely.",
        },
        "mistakes": [
            "Confusing TON and TOF: TON delays turning ON; TOF keeps output ON for a delay AFTER trigger turns OFF.",
        ],
        "glossary": [
            ("PT (Preset Time)", "Target timer duration (e.g., 5.0 s)."),
            ("ET (Elapsed Time)", "Live running count showing how long the timer has been active."),
            ("CTU / CTD / CTUD", "Count Up, Count Down, and Up/Down counters."),
        ],
        "rule_of_thumb": "Dwell / hold before retracting → TON. Cooling air blast after turning off → TOF!",
    },
    "l5-m1": {
        "objectives": [
            "Spot trapped opposing pilot signals (signal overlap) immediately in any sequence.",
            "Understand why A+B+A−B− has NO overlap while A+B+B−A− conflicts directly.",
        ],
        "worked_example": {
            "title": "Spotting the Conflict in A+ B+ B− A−",
            "given": "Direct pneumatic sequence where a1→B+, b1→B−, b0→A−, a0→A+.",
            "steps": [
                "1. Step 1 (A+): Cylinder A extends and presses limit switch a1.",
                "2. Step 2 (B+): a1 triggers pilot 14 of valve B → Cylinder B extends and hits b1.",
                "3. Step 3 (B−): b1 triggers pilot 12 of valve B — OH NO! Cylinder A hasn't moved yet, so a1 is STILL holding pilot 14 ON!",
                "4. Both 14 AND 12 push valve B together → SPOOL FREEZES (Signal Overlap!).",
            ],
            "answer": "Any time the same letter appears consecutively with opposite signs (B+ then B−), direct control overlaps!",
        },
        "mistakes": [
            "Assuming a higher air pressure (8 bar) fixes overlap — both sides rise to 8 bar and stay deadlocked!",
        ],
        "glossary": [
            ("Signal Overlap", "Opposing pilots 14/X and 12/Y pressurized at the exact same instant on a bistable valve."),
            ("Motion-Step Diagram", "Graph plotting each cylinder's stroke (0 or 1) step-by-step across one full cycle."),
        ],
        "rule_of_thumb": "Write the sequence out — if you see `B+ B−` or `A+ A−` side-by-side, reach for Cascade immediately!",
    },
    "l5-m2": {
        "objectives": [
            "Split any 2- or 3-cylinder sequence into conflict-free Cascade groups.",
            "Apply the (N − 1) reversing-valve rule and know when to switch to a Step-Counter.",
        ],
        "worked_example": {
            "title": "Splitting a 3-Cylinder UNIT-3 Exam Sequence",
            "given": "Sequence:  A+ B+ B− C+ C− A−",
            "steps": [
                "1. Scan left-to-right, draw a split bar `|` just before a letter repeats:",
                "   Group 1:  A+ B+  |  Group 2:  B− C+  |  Group 3:  C− A−",
                "2. Count groups:  N = 3 groups.",
                "3. Reversing 5/2 memory valves needed = N − 1 = 3 − 1 = 2 reversing valves!",
                "4. Each group powers ONLY its own steps, so B+ (G1) never collides with B− (G2), and C+ (G2) never collides with C− (G3)!",
            ],
            "answer": "3 groups  |  2 cascade reversing valves  |  Zero signal overlap!",
        },
        "mistakes": [
            "Splitting into too many groups unnecessarily — extra cascade valves add pressure drop and slow response.",
        ],
        "glossary": [
            ("Cascade Group", "A separate pressure manifold line energized for one conflict-free slice of the sequence."),
            ("Step-Counter", "Shift-register alternative ideal for 4+ groups with zero stacked pressure drop."),
        ],
        "rule_of_thumb": "Never let the same letter appear twice in one group. Valves needed = Groups − 1.",
    },
    "l5-m3": {
        "objectives": [
            "Size a gas-loaded bladder accumulator using polytropic gas law (p·Vⁿ = const).",
            "Pick adiabatic (n = 1.4) vs isothermal (n = 1.0) exponent correctly.",
            "Estimate heat generated by throttling pressure drops (P_loss = ΔP × Q / 600).",
        ],
        "worked_example": {
            "title": "Emergency Wind-Turbine Blade-Pitch Accumulator",
            "given": "Usable discharge ΔV = 2.0 L, p₁ = 80 bar abs, p₂ = 140 bar abs, fast emergency (< 15 s → n = 1.4), p₀ = 72 bar abs.",
            "steps": [
                "1. Formula:  V₀ = ΔV × (p₁ / p₀)^(1/n)  ÷  [1 − (p₁ / p₂)^(1/n)]",
                "2. Numerator:  2.0 × (80/72)^(0.714) = 2.0 × 1.078 = 2.156",
                "3. Denominator:  1 − (80/140)^(0.714) = 1 − 0.671 = 0.329",
                "4. Gas volume:  V₀ = 2.156 / 0.329 = 6.55 L  →  Pick next standard bottle: 10 L!",
            ],
            "answer": "Minimum V₀ = 6.55 L  →  Specify a standard 10 L bladder accumulator.",
        },
        "mistakes": [
            "Using gauge pressure instead of ABSOLUTE pressure (p_abs = p_gauge + 1.013 bar) in gas-law ratios!",
        ],
        "glossary": [
            ("Adiabatic (n = 1.4)", "Fast charge/discharge where N₂ has no time to lose heat to the oil."),
            ("Isothermal (n = 1.0)", "Very slow pressure change where gas stays at steady room temperature."),
        ],
        "rule_of_thumb": "Always round your calculated V₀ UP to the next commercial accumulator size (e.g., 4, 6, 10, 20 L).",
    },
    "l5-m4": {
        "objectives": [
            "Explain why PLCs replaced huge hard-wired relay panels in modern factories.",
            "Trace the deterministic 4-stage IEC 61131-3 PLC scan cycle.",
            "Map physical sensors/solenoids cleanly to VirtualIOBus addresses (DI/DO/AI/AO).",
        ],
        "worked_example": {
            "title": "Translating a Latching Cylinder to PLC Tags",
            "given": "Continuous reciprocation (UNIT-5 LOGO! LLD): START, STOP, a0, a1 → 1M1, 1M2.",
            "steps": [
                "1. Inputs:  DI0 = START (NO), DI1 = STOP (NC), DI2 = a0 (retracted), DI3 = a1 (extended).",
                "2. Memory bit:  M0 = Run Latch (dominant-OFF).",
                "3. Outputs:  DO0 = Solenoid 1M1 (A+), DO1 = Solenoid 1M2 (A−).",
                "4. Every ~2 ms, the PLC reads DI0–DI3, updates M0 & ladder rungs, and writes DO0–DO1!",
            ],
            "answer": "Change the sequence anytime in software — zero panel rewiring!",
        },
        "mistakes": [
            "Assuming PLC outputs update mid-rung instantly — in standard scan cycles, all DO bits commit together at end of scan!",
        ],
        "glossary": [
            ("Input / Output Image", "Snapshot memory tables frozen during each scan so logic sees consistent sensor states."),
            ("Structured Text (ST)", "Pascal-like text language in IEC 61131-3 for math & complex state machines."),
            ("VirtualIOBus", "FluidLab Studio's trait boundary allowing pluggable Relay or PLC engines without editing physics."),
        ],
        "rule_of_thumb": "Scan order forever: Inputs → Program → Outputs → Housekeeping!",
    },
}
