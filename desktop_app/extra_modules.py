"""
5 Extra Deep Student-Friendly Modules (expanding curriculum from 20 → 25 modules,
giving 5 focused chapters in EVERY single level!).
"""

from __future__ import annotations

from typing import Any

EXTRA_LEVEL_MODULES: dict[int, list[dict[str, Any]]] = {
    1: [
        {
            "id": "l1-m5",
            "title": "Compressors, Air Tanks & Dryers (How Air Is Made!)",
            "summary": "From room air to clean dry 6 bar shop air — piston, rotary screw, vane compressors, receiver sizing, and air dryers.",
            "standards": [],
            "pdf_ref": "UNIT-1 ppt.pdf — Lectures 3 & 4",
            "sections": [
                {
                    "heading": "Why You Can't Just Use a Fan",
                    "body": "Fans move huge air volume at tiny pressure (0.05 bar). To run pneumatic cylinders at 6–10 bar, factories use positive-displacement compressors that trap air packets and squeeze them into a much smaller space."
                },
                {
                    "heading": "3 Main Compressor Types",
                    "body": "1) Reciprocating Piston: Works like a bike pump/engine cylinder — great for small workshops, single-stage up to ~8 bar, multi-stage with intercooler up to 35+ bar.  2) Rotary Screw: Two helical screws mesh smoothly — delivers steady, pulse-free, quiet air 24/7 for entire factories!  3) Sliding Vane: Compact and low-vibration up to 8–10 bar."
                },
                {
                    "heading": "Air Receiver (Tank) & Dryers",
                    "body": "The receiver tank stores compressed air like a buffer battery so the compressor isn't starting/stopping every second, cools hot air to drop out water condensate, and removes pressure pulses. Refrigerated dryers cool air to +3 °C dew point (standard shops); adsorption/desiccant dryers hit −40 °C (painting, pharma, electronics)."
                },
            ],
            "formulas": [
                {"label": "Boyle's Law (Constant Temp)", "latex": "P_1 V_1 = P_2 V_2 \\quad \\text{(abs. pressure!)}"}
            ],
            "real_world": "A single car-assembly plant runs massive water-cooled rotary screw compressors feeding 10,000+ L buffer tanks and refrigerated dryers so robotic weld guns never stall or rust.",
        }
    ],
    2: [
        {
            "id": "l2-m5",
            "title": "Hydraulic Motors & Special Cylinders Explained",
            "summary": "Turning fluid power into continuous spinning torque (gear, vane, piston motors) plus tandem, telescopic, rodless & impact cylinders.",
            "standards": [],
            "pdf_ref": "UNIT-1 ppt.pdf — Lectures 6 & 7",
            "sections": [
                {
                    "heading": "Pump vs. Hydraulic Motor",
                    "body": "A pump turns motor spin into fluid flow. A hydraulic motor does the exact REVERSE — turns pressurized fluid flow into continuous spinning torque! Same families exist: Gear motors (high speed, rugged), Vane motors (quiet, smooth), and Axial/Radial Piston motors (massive low-speed torque!)."
                },
                {
                    "heading": "Choosing the Right Special Cylinder",
                    "body": "Need 2× force in a tight slot? Tandem cylinder. Need equal force & speed both ways? Through-rod cylinder. Need giant lift height folded small? Telescopic cylinder. Need zero rod stick-out? Rodless magnetic cylinder. Need 5–10 m/s punch speed? Impact cylinder! Need 90°/180° swing? Rack-and-pinion rotary actuator!"
                },
            ],
            "formulas": [
                {"label": "Ideal Hydraulic Motor Torque", "latex": "T = \\frac{V_d \\cdot \\Delta P}{20\\pi} \\quad [\\text{N}\\cdot\\text{m}]"}
            ],
            "real_world": "Heavy excavators use radial-piston hydraulic motors inside their wheel hubs/track drives because they deliver mountain-moving torque at slow crawl speeds without giant gearboxes!",
        }
    ],
    3: [
        {
            "id": "l3-m5",
            "title": "Pneumatic Time-Delay, Unloading & Fail-Safe Design",
            "summary": "Creating pure-air delays without electricity, unloading fixed pumps cheaply, and designing safe shutdown states.",
            "standards": [],
            "pdf_ref": "UNIT-2.pdf — Lectures 11 & 15",
            "sections": [
                {
                    "heading": "How a Pure Pneumatic Time-Delay Valve Works",
                    "body": "A pneumatic timer needs zero wires! It combines three tiny parts inside one block: (1) a one-way flow control restrictor, (2) a miniature air reservoir tank, and (3) a pilot-operated 3/2 valve. Air trickles slowly into the mini tank — once pressure climbs past the shift point (e.g., after 3 s), the 3/2 valve clicks ON!"
                },
                {
                    "heading": "Fail-Safe Thinking Before Building Any Circuit",
                    "body": "Before pressing Start on any press or lift, ask: 'If a hose bursts or power cuts RIGHT NOW, what happens?' Vertical loads need Pilot-Check or Counterbalance valves; clamping presses need safe release/vent dump valves; pneumatic exhausts need mufflers to protect workers' hearing."
                },
            ],
            "formulas": [
                {"label": "Delay Scaling Idea", "latex": "t_{\\text{delay}} \\propto \\frac{V_{\\text{tank}}}{A_{\\text{throttle}}}"}
            ],
            "real_world": "Explosive chemical-paint booths use pure pneumatic time-delay valves so zero electrical sparks ever exist inside the hazardous zone.",
        }
    ],
    4: [
        {
            "id": "l4-m5",
            "title": "Hands-On Troubleshooting: Finding Faults Fast!",
            "summary": "Real shop-floor diagnostic checklist for cylinders that won't move, move slowly, overheat, or freeze mid-cycle.",
            "standards": [],
            "pdf_ref": "UNIT-2 & UNIT-3 Practical Diagnostics",
            "sections": [
                {
                    "heading": "Symptom 1: Cylinder Doesn't Move at All",
                    "body": "Check in exact order: (1) Is air/pump supply ON and at rated pressure? (2) Does the valve LED/manual-override pin shift the spool? (3) Are both opposing pilots ON together (signal overlap)? (4) Is an exhaust port plugged or frozen?"
                },
                {
                    "heading": "Symptom 2: Jerky / Spongy / Slow Motion",
                    "body": "For pneumatics: check clogged exhaust muffler, sticky spool from wet rusty air, or meter-in being used instead of meter-out! For hydraulics: check trapped air (bleed it!), low oil level, or worn internal piston seals leaking past."
                },
                {
                    "heading": "Symptom 3: Hydraulic System Overheating (> 65 °C)",
                    "body": "Most common cause: oil dumping continuously over a relief valve (wrong center position or stuck relief!). Also check dirty heat-exchanger fins, wrong thick/thin oil grade, or undersized return tubing."
                },
            ],
            "formulas": [],
            "real_world": "Good maintenance technicians solve 80% of breakdowns in under 5 minutes by checking Pressure → Signal → Exhaust → Load in that exact order!",
        }
    ],
    5: [
        {
            "id": "l5-m5",
            "title": "Energy Saving, Air Leaks & Smart Predictive Maintenance",
            "summary": "Cutting factory electricity bills by fixing tiny air leaks, using VFD pumps, and spotting wear early with pressure signatures.",
            "standards": [],
            "pdf_ref": "Industry 4.0 Enrichment",
            "sections": [
                {
                    "heading": "Why Tiny Air Leaks Cost a Fortune",
                    "body": "Compressed air is the MOST expensive utility in a factory (only ~10–15% of input electricity becomes useful cylinder work!). A single 3 mm pinhole leak at 6 bar leaks continuously 24/7 — wasting roughly 2.5 kW of compressor electricity (~₹1.5–2 Lakh per year per leak!)."
                },
                {
                    "heading": "Smart Predictive Maintenance (Digital Twins)",
                    "body": "Modern factories mount low-cost pressure & temperature sensors on manifolds and track cycle time + pressure curves continuously. A slightly slower extension or creeping pressure drop flags worn piston seals or a clogging filter WEEKS before a costly production breakdown!"
                },
            ],
            "formulas": [
                {"label": "Throttling Power Loss", "latex": "P_{\\text{loss}} = \\frac{\\Delta P \\cdot Q}{600} \\quad [\\text{kW}]"}
            ],
            "real_world": "Automotive plants now use ultrasonic leak cameras to walk production lines once a quarter, paying back their entire energy-audit tool cost in under 3 months!",
        }
    ],
}
