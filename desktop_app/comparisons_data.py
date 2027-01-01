"""
12 Detailed, Student-Friendly Comparison / Differentiation Tables!
Every single differentiation contains 6 to 7 clear, factually verified points.
"""

from __future__ import annotations

from typing import Any

COMPARISONS: dict[str, dict[str, Any]] = {
    "hyd_vs_pneu": {
        "title": "Hydraulics vs. Pneumatics (7 Key Differences)",
        "headers": ["Point", "Hydraulics (Oil)", "Pneumatics (Compressed Air)"],
        "rows": [
            ["1. Working Fluid", "Mineral oil / synthetic liquid (virtually incompressible)", "Filtered compressed air / gas (highly compressible)"],
            ["2. Working Pressure", "High: typically 20 – 420 bar", "Low to moderate: typically 4 – 10 bar (usually 6 bar)"],
            ["3. Output Force", "Very high (kN to MN) — ideal for heavy presses & cranes", "Light to moderate (N to few kN) — ideal for clamps & pick-and-place"],
            ["4. Speed & Response", "Moderate, super smooth & precise positioning", "Very fast cycling speeds, springy/bouncy under changing load"],
            ["5. Exhaust / Return", "Closed loop — return hose carries oil back to reservoir tank", "Open loop — vents directly to atmosphere via muffler"],
            ["6. Cleanliness & Fire", "Leaks are messy; mineral oil carries fire hazard", "Very clean, safe for food, pharma & explosive zones"],
            ["7. Operating Cost", "Higher upfront cost, high efficiency when unloaded", "Air leaks waste 20–30% compressor power; cheaper valves"],
        ],
    },
    "meter_modes": {
        "title": "Meter-In vs. Meter-Out vs. Bleed-Off Speed Control (6 Points)",
        "headers": ["Point", "Meter-In", "Meter-Out ★", "Bleed-Off (Hydraulic)"],
        "rows": [
            ["1. Throttle Location", "Before cylinder inlet port", "On cylinder exhaust port", "Parallel tee BEFORE cylinder (to tank)"],
            ["2. What It Controls", "Fluid entering the piston", "Fluid leaving the piston", "Excess pump flow diverted to tank"],
            ["3. Opening Valve Does", "Speeds UP the cylinder", "Speeds UP the cylinder", "SLOWS DOWN the cylinder!"],
            ["4. Overrunning Loads", "Poor — cylinder jumps/lunges!", "EXCELLENT — back-pressure cushions load!", "Poor — cannot hold overrunning load"],
            ["5. Best Medium", "Steady resistive hydraulic loads", "Almost ALL pneumatic cylinders + pulling loads", "Constant-load hydraulic feeds"],
            ["6. Energy / Heat Loss", "Moderate–high (pump near relief)", "Can intensify rod-end pressure", "Lowest heat (pump sees load pressure only)"],
        ],
    },
    "direct_vs_indirect": {
        "title": "Direct vs. Indirect Actuation (6 Key Differences)",
        "headers": ["Point", "Direct Actuation", "Indirect Pilot Actuation ★"],
        "rows": [
            ["1. How Air Reaches Cyl", "Full working flow passes through button valve", "Main 5/2 valve near cylinder handles big flow"],
            ["2. Control Signal", "Same line as main power line", "Tiny 4 mm pilot line shifts main valve spool"],
            ["3. Cylinder Size Limit", "Best for small bores (≤ 32 mm)", "Required for medium & large bores (> 32 mm)"],
            ["4. Button Effort", "Stiffer / heavier push at high flow", "Super light effortless finger push"],
            ["5. Hose Length Effect", "Long hoses cause big ΔP & slow speed", "Fast crisp switching even 10+ m away"],
            ["6. Logic Expandability", "Hard to add AND/OR/safety interlocks", "Easy to add Shuttle, Dual-P & limit switches"],
        ],
    },
    "sac_vs_dac": {
        "title": "Single-Acting vs. Double-Acting Cylinder (6 Key Differences)",
        "headers": ["Point", "Single-Acting (SAC)", "Double-Acting (DAC)"],
        "rows": [
            ["1. Power Strokes", "ONE direction only (spring returns)", "BOTH extend & retract powered by fluid"],
            ["2. Number of Ports", "1 working port (+ breather/vent)", "2 working ports (Cap A & Rod B)"],
            ["3. Air Consumption", "Low (~50% less air per cycle!)", "Higher (fills both chambers every cycle)"],
            ["4. Control Valve", "Simple 3/2-way NC valve", "Requires 4/2, 5/2, or 5/3-way valve"],
            ["5. Stroke Length", "Short (typically ≤ 100 mm due to spring)", "Long (25 mm up to 1,500+ mm)"],
            ["6. Typical Uses", "Clamping, ejectors, diverter gates", "Pick-and-place, presses, cranes, CNC vises"],
        ],
    },
    "sr_vs_bistable": {
        "title": "Single-Solenoid (SR) vs. Double-Solenoid (Bistable) Valve (6 Points)",
        "headers": ["Point", "Single-Solenoid (Spring Return)", "Double-Solenoid (Bistable)"],
        "rows": [
            ["1. Number of Coils", "1 solenoid + 1 return spring", "2 solenoids (no return spring)"],
            ["2. Power-Loss Behavior", "Spring snaps spool HOME (fail-safe!)", "HOLDS last switched position!"],
            ["3. Signal Needed", "Continuous holding power", "Brief electrical pulse only"],
            ["4. Memory Location", "Needs electrical latch relay (K1)", "Built-in mechanical spool memory"],
            ["5. Overlap Risk", "None (only one coil exists!)", "YES — opposing coils freeze spool!"],
            ["6. Heat / Power Use", "Coil draws power whole time active", "Zero holding power between switches"],
        ],
    },
    "dcv_4_2_vs_5_2": {
        "title": "4/2-Way vs. 5/2-Way Directional Control Valve (6 Points)",
        "headers": ["Point", "4/2-Way DCV", "5/2-Way DCV"],
        "rows": [
            ["1. Main Ports", "4 ports: P, A, B, T", "5 ports: 1, 2, 3, 4, 5"],
            ["2. Exhaust / Return", "ONE shared return/tank port (T)", "TWO separate exhaust ports (3 & 5)"],
            ["3. Independent Speed", "Harder — exhausts merge into one pipe", "EASY — muffler/throttle each exhaust port!"],
            ["4. Primary Medium", "Dominant in Hydraulics (oil returns to tank)", "Dominant in Pneumatics (clean air vents)"],
            ["5. Dual-Pressure Option", "Single supply pressure P only", "Can even feed 2 different pressures on ports 3/5!"],
            ["6. Standard Port Labels", "ISO 1219 letters (P, A, B, T, X, Y)", "ISO 5599 numbers (1, 2, 3, 4, 5, 12, 14)"],
        ],
    },
    "cav_vs_aer": {
        "title": "Cavitation vs. Aeration (6 Key Differences)",
        "headers": ["Point", "Cavitation", "Aeration"],
        "rows": [
            ["1. What Forms Bubbles", "Oil vaporizes when suction drops below vapor pressure", "Outside air gets sucked in through leaks/foaming"],
            ["2. Main Cause", "Clogged strainer, tiny suction pipe, cold thick oil", "Loose suction clamp, worn shaft seal, low tank oil"],
            ["3. Sound / Symptom", "Sharp metallic 'marbles/gravel in blender' whine", "Spongy, noisy foam & irregular jerky movement"],
            ["4. Damage Mechanism", "Bubbles implode violently → pits steel gears/pistons", "Oil oxidizes fast, overheats & loses stiffness"],
            ["5. Oil Appearance", "Often looks normal when stopped", "Milky, frothy, bubbly foam on top of tank"],
            ["6. Quick Fix", "Clean strainer, widen suction hose, warm oil gently", "Tighten clamps, replace shaft seal, submerge return"],
        ],
    },
    "servo_vs_prop": {
        "title": "Servo Valve vs. Proportional Valve (6 Key Differences)",
        "headers": ["Point", "Electro-Hydraulic Servo Valve", "Proportional Control Valve"],
        "rows": [
            ["1. Precision / Hysteresis", "Ultra-precise (< 0.2% hysteresis)", "Good industrial accuracy (1–3% hysteresis)"],
            ["2. Response Speed", "Very fast (50–150 Hz bandwidth)", "Moderate (5–20 Hz bandwidth)"],
            ["3. Spool Lap", "Zero-lap (razor-sharp response)", "Positive overlap (slight dead-band)"],
            ["4. Oil Cleanliness", "Demands ultra-clean ISO 15/13/10!", "Tolerates standard ISO 18/16/13"],
            ["5. Actuator Type", "Torque motor + flapper-nozzle stage", "Proportional solenoid pushing spool"],
            ["6. Cost & Usage", "Expensive — aircraft, test rigs, CNC", "5× cheaper — presses, excavators, molding"],
        ],
    },
    "pressure_valves_cmp": {
        "title": "Relief vs. Reducing vs. Sequence Valve (6 Key Differences)",
        "headers": ["Point", "Relief Valve", "Reducing Valve", "Sequence Valve"],
        "rows": [
            ["1. Normal State", "Normally Closed (NC)", "Normally Open (NO)", "Normally Closed (NC)"],
            ["2. Drain Line", "Internal drain (to tank)", "External drain (L / Y)", "External drain (L / Y)"],
            ["3. Pressure Sensed", "Upstream (inlet / pump)", "Downstream (secondary branch)", "Upstream (primary clamp)"],
            ["4. Main Job", "Safety cap — dumps excess to tank", "Lowers pressure for delicate branch", "Orders Cyl A → THEN Cyl B!"],
            ["5. Outlet Connects To", "Tank / atmosphere", "Secondary working branch", "Secondary cylinder / circuit"],
            ["6. Example Use", "Protects every hydraulic pump", "Soft chuck holding thin tube", "Clamp workpiece FIRST, then drill!"],
        ],
    },
    "relay_vs_plc": {
        "title": "Hard-Wired Relay Panel vs. PLC Control (7 Key Differences)",
        "headers": ["Point", "Relay Control Panel", "PLC (Programmable Logic Controller)"],
        "rows": [
            ["1. Changing Logic", "Must physically cut & rewire cabinet!", "Edit software ladder & download in seconds!"],
            ["2. Moving Parts", "Mechanical armature & contacts (wear out!)", "Solid-state electronics (millions of cycles)"],
            ["3. Switching Speed", "Slow (10–25 ms + contact bounce)", "Fast deterministic scan (~1–5 ms)"],
            ["4. Cabinet Size", "Huge & heavy for 30+ relays", "Compact DIN-rail brick with plug-in I/O"],
            ["5. Troubleshooting", "Slow multimeter probing across wires", "Live screen highlights green/red contacts!"],
            ["6. Timers / Counters", "Buy & wire separate expensive modules", "Unlimited built-in software TON/TOF/CTU!"],
            ["7. Reliability / Noise", "Dust/vibration pits contacts over time", "Built for 0–60 °C, EMI-shielded, opto-isolated"],
        ],
    },
    "cascade_vs_step": {
        "title": "Cascade Method vs. Step-Counter Method (6 Key Differences)",
        "headers": ["Point", "Cascade Method", "Step-Counter (Shift Register)"],
        "rows": [
            ["1. Best Group Count", "Simple 2–3 pressure groups", "Complex 4+ step sequences"],
            ["2. Valves Required", "N − 1 reversing 5/2 valves", "1 step module per stroke step"],
            ["3. Pressure Drop", "Drops through stacked series valves!", "Full fresh supply on EVERY active step!"],
            ["4. Signal Overlap Fix", "Only ONE group manifold energized at once", "Only ONE single step output active at once"],
            ["5. Expansion Ease", "Hard to insert extra steps later", "Just snap one extra step module inline"],
            ["6. Troubleshooting", "Trace group supply line G1/G2/G3", "LED/indicator shows exact stuck step #!"],
        ],
    },
    "lam_vs_turb": {
        "title": "Laminar vs. Turbulent Pipe Flow (6 Key Differences)",
        "headers": ["Point", "Laminar Flow (Re < 2000)", "Turbulent Flow (Re > 4000)"],
        "rows": [
            ["1. Fluid Motion", "Smooth, neat parallel streamlines", "Chaotic swirling eddies & cross-mixing"],
            ["2. Pressure Drop ΔP", "Grows linearly with flow (ΔP ∝ Q)", "Grows quadratically (ΔP ∝ Q²) — explodes!"],
            ["3. Noise & Vibration", "Very quiet, gentle operation", "Hissing, whistling & pipe vibration"],
            ["4. Heat Generation", "Minimal viscous waste heat", "High friction → rapidly overheats oil"],
            ["5. Velocity Profile", "Parabolic (center moves 2× average!)", "Blunted / flatter across pipe diameter"],
            ["6. Where Wanted", "Hydraulic transmission lines!", "Heat exchangers (better cooling mixing!)"],
        ],
    },
}

MODULE_COMPARISON_MAP: dict[str, str] = {
    "l1-m1": "hyd_vs_pneu",
    "l1-m3": "lam_vs_turb",
    "l1-m4": "cav_vs_aer",
    "l2-m1": "dcv_4_2_vs_5_2",
    "l2-m2": "sac_vs_dac",
    "l2-m4": "pressure_valves_cmp",
    "l3-m1": "meter_modes",
    "l3-m2": "direct_vs_indirect",
    "l4-m3": "sr_vs_bistable",
    "l5-m2": "cascade_vs_step",
    "l5-m4": "relay_vs_plc",
}
