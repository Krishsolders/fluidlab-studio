"""
Gradual 3-Tier Mastery Ladder for ALL 20 FluidLab Studio modules:
  🟢 BASIC        — Zero-jargon foundation (start here!)
  🟡 INTERMEDIATE — Sizing, wiring, selection & exam mastery
  🟣 MASTER       — Real-world diagnostics, edge cases & cutting-edge tech
"""

from __future__ import annotations

MASTERY_LADDERS: dict[str, tuple[str, str, str]] = {
    "l1-m1": (
        "Pressurized liquid (oil) gives huge rigid force; compressed air gives clean fast motion. Pressure P = F / A spreads equally inside a closed fluid.",
        "Always check both extend force (full cap area πD²/4) and retract force (annular area π(D²−d²)/4). Account for seal friction (~5–10%) and line losses.",
        "Real hydraulic systems account for oil bulk modulus β (0.5% compression / 100 bar), thermal expansion (+8 bar/°C if trapped!), and pressure-spike waterhammer when valves slam shut.",
    ),
    "l1-m2": (
        "Flow rate Q stays constant along a pipe: narrow pipe = faster speed v, wide pipe = slower speed v (Q = A × v).",
        "Size pipes by ISO 4413 velocity limits (suction ≤ 1.2, return ≤ 3, pressure ≤ 6 m/s) and compute motor power P = (P_bar × Q_Lpm) / (600 × η_o).",
        "Sharp valve edges obey Q = C_d·A·√(2ΔP/ρ). Throttling drops energy directly to heat (10 bar × 60 L/min = 1 kW heat) — modern machines use load-sensing or VFD pumps instead!",
    ),
    "l1-m3": (
        "Viscosity is how thick oil feels. ISO VG 46 simply means 46 cSt thickness measured at 40 °C.",
        "Use Re = v·D/ν to keep pipe flow laminar (< 2000) and avoid overheating oil past 60 °C (life halves every +10 °C!).",
        "ISO 4406 particle counts (e.g., 15/13/10 for servo valves) matter even more than viscosity grade — 75%+ of pump/valve failures come from dirt & water.",
    ),
    "l1-m4": (
        "Raw shop air is wet & rusty. Pass it through Filter → Regulator → Lubricator (FRL) before touching valves.",
        "Prevent cavitation by keeping pump suction pressure well above vapor pressure (clean strainer, flooded inlet, proper hose size). Always fit silencers < 80 dBA.",
        "Under ISO 4413/4414, verify residual accumulator & cylinder energy is zeroed with LOTO dump valves. Watch for diesel effect (trapped air igniting oil at > 800 °C).",
    ),
    "l2-m1": (
        "A DCV's name = Ports / Positions (5/2 has 5 ports, 2 boxes). Numbers (1–5, 12, 14) = air; Letters (P, T, A, B, X, Y) = oil.",
        "Pick neutral centers intentionally: Tandem unloads a fixed pump while locking cylinders; Closed holds load but needs relief/unloading; Float lets external loads move.",
        "Match spool lap (positive overlap for zero-creep load holding vs. zero-lap for servo tracking) and CETOP mounting class (NG6 up to ~80 L/min, NG10 up to ~120 L/min).",
    ),
    "l2-m2": (
        "Positive-displacement pumps make FLOW (never pressure — load resistance creates pressure!). Cylinders turn pressure back into push/pull force.",
        "Select Gear for rugged low-cost < 250 bar, Vane for quiet mid-pressure < 175 bar, Axial Piston for high pressure > 250 bar & variable swash-plate flow.",
        "Specify Viton/FKM seals for > 100 °C or bio-esters, cushioned end-caps for fast heavy loads, and monitor volumetric efficiency drift to predict internal wear weeks early.",
    ),
    "l2-m3": (
        "Check valves pass flow one way only. Shuttle = OR logic (either button). Dual-Pressure = AND logic (both hands for safety!).",
        "Add Pilot-Operated Check (POC) valves (3:1–4:1 pilot ratio) for leak-free vertical holding, and mount Quick Exhaust Valves directly on cylinder ports.",
        "Real press safety (ISO 13851 Type III) adds a 0.5 s simultaneity window so operators cannot tie down one button and defeat two-hand protection.",
    ),
    "l2-m4": (
        "Relief valves protect pumps from exploding (safety cap!). Accumulators act like rechargeable hydraulic batteries using dry Nitrogen (N₂).",
        "Keep Relief (NC, internal drain), Reducing (NO, external drain), Sequence (NC, external drain), and Counterbalance distinct — never forget external drain lines!",
        "Servo valves hit 50–150 Hz with < 0.2% hysteresis for precision aerospace/CNC, while proportional valves trade slight dead-band for 5× lower cost & better dirt tolerance.",
    ),
    "l3-m1": (
        "Pinch the air coming OUT (meter-out) to control cylinder speed smoothly without jumping.",
        "Point the check-valve bypass so free flow bypasses when retracting while restricting exhaust during extension. Remember: opening bleed-off slows the cylinder!",
        "Check rod-seal pressure intensification in hydraulic meter-out: P_int = (P_sup·A_cap + F_load) / A_ann can exceed pump rating under heavy overrunning loads!",
    ),
    "l3-m2": (
        "Direct control runs full air through your button; indirect control uses a tiny pilot puff to shift a big main valve.",
        "Switch to indirect pilot control whenever bore > 32 mm or hose > 3 m to eliminate pressure drop and sluggish switching.",
        "Eliminate dead-volume waste by mounting ISO 5599 valve islands right beside actuators — cutting factory compressed-air leak & cycling cost by 20–30%.",
    ),
    "l3-m3": (
        "Regenerative circuits loop rod-end oil back into cap-end for fast approach. Sequence valves enforce Clamp → Drill order.",
        "Use hi-lo dual pumps to slash motor wattage 50–70% on hydraulic presses, and set counterbalance cracking pressure to 1.3 × max gravity load pressure.",
        "Match cylinder ratio A_p ≈ 2·A_r for equal extend/retract regenerative speeds, and add thermal relief whenever oil stays trapped between closed check/counterbalance valves.",
    ),
    "l3-m4": (
        "Two cylinders tee'd in parallel will NOT move evenly — fluid always takes the lighter, easier side first!",
        "In series synchronization, match A₁(annular) = A₂(cap) — or use a double-rod cylinder 1 — and bleed air thoroughly so oil stays stiff.",
        "Accuracy hierarchy: simple tee (±10–50%), rotary gear flow divider (±2–5%), dual proportional servo valves with linear encoders (±0.01–0.05 mm).",
    ),
    "l4-m1": (
        "24V DC control rungs are shock-safe. A relay coil (K1) holds itself ON via its own NO seal-in contact once START is tapped.",
        "Always wire NC STOP in series OUTSIDE the START/K1 parallel branch so Dominant-OFF safety cuts power even if START sticks!",
        "Follow IEC 60204-1 wire coloring (+24V dark blue, 0V blue/white) and design dual-channel safety relays (ISO 13849 PL d/e) for hazardous press zones.",
    ),
    "l4-m2": (
        "IEC 60617 cheat code: A1–A2 = Coil, 13–14 = Normally Open (NO), 11–12 = Normally Closed (NC).",
        "Use magnetic T-slot reed / Hall sensors on cylinders (no contact wear!) and wire flyback diodes across every DC solenoid to kill inductive spikes.",
        "Choose PNP (sourcing, IEC/India standard) vs. NPN (sinking), verify IP67 rating for coolant/washdown zones, and read coil cross-reference tables accurately.",
    ),
    "l4-m3": (
        "Single-solenoid (SR) snaps home on power loss (like a doorbell). Double-solenoid (bistable) stays put (like a wall switch).",
        "When designing with SR valves, supply memory electrically with a latching relay K1; with bistable valves, never energize both coils at once!",
        "Adopt hit-and-hold PWM solenoid drivers to cut coil power by 70%, and use manual override pins carefully during dead-power commissioning.",
    ),
    "l4-m4": (
        "TON waits before turning ON (dwell/hold). TOF stays ON briefly after turning OFF. CTU counts completed cycles.",
        "Combine a TON dwell timer (e.g., 5 s heat-stake) with a CTU batch counter that drops K1 cleanly when the target part count completes.",
        "Distinguish TONR (retentive elapsed time surviving power interruptions) and handle rising-edge one-shots so a held limit switch never double-counts!",
    ),
    "l5-m1": (
        "Signal overlap happens when pilot 14 and pilot 12 BOTH push a bistable valve together — the spool freezes dead!",
        "Scan any sequence left-to-right: back-to-back opposing moves of the same cylinder (e.g., B+ B−) guarantee overlap without isolation.",
        "Verify every multi-cylinder sequence using a full displacement-step diagram plus limit-switch overlap shading before touching hardware or software.",
    ),
    "l5-m2": (
        "Split repeating letters into groups (A+ B+ | B− A−). Number of cascade reversing valves = Groups − 1.",
        "End-of-group limit switches flip the reversing valve to shift supply pressure cleanly from Group 1 to Group 2, killing conflicting pilots!",
        "For 4+ groups, replace stacked cascade valves with a Step-Counter (zero stacked ΔP) or move the sequence into a PLC state machine / SFC.",
    ),
    "l5-m3": (
        "Bladder accumulators compress dry Nitrogen (N₂) to store oil energy like a springy battery. NEVER use oxygen!",
        "Pick pre-charge p₀ = 0.8–0.9 × p_min, use n = 1.4 for fast bursts and n = 1.0 for slow thermal buffer, then round V₀ UP to a standard bottle size.",
        "Always convert gauge → absolute pressure inside gas-law ratios, install an ISO 4413 safety isolation/bleed block, and inspect N₂ pre-charge every 6 months.",
    ),
    "l5-m4": (
        "PLCs replace bulky relay cabinets with rugged computers running a repeating loop: Read Inputs → Run Ladder → Write Outputs.",
        "Map buttons/sensors to DI, solenoids to DO, pressure transducers to AI (0–10V / 4–20mA — 4 mA detects broken wires!), and keep safety E-stops hard-wired.",
        "Separate physics (fluid-core) from logic (control-core) over a VirtualIOBus trait so LD, FBD, ST, and SFC engines swap seamlessly in digital-twin rigs.",
    ),
}
