"""
Two-Mode Context-Aware Fluid Power Q&A Engine (100% FREE, NO API key needed!):
  - Mode A: Give ANY topic -> generates 3 targeted Pneumatics/Hydraulics/PLC
            questions with model answers & grading keywords (uses live web
            Wikipedia/DDG summary when online to enrich answers!).
  - Mode B: Ask ANY question -> returns a rich, structured, LONG point-wise
            engineering answer (Overview, Step-by-Step Airflow/Oilflow,
            Key Formula/Rule, Real Example, Exam Tip) PLUS automatically picks
            the best matching labeled diagram!
"""

from __future__ import annotations

import re
from typing import Any

from .online_service import fetch_ddg_instant, fetch_wikipedia_summary


# Knowledge matcher mapping keywords -> (title, diagram_key, point-wise sections)
TOPIC_KB: list[tuple[list[str], str, str, list[str]]] = [
    (["5/2", "five", "dcv", "spool", "port 14", "port 12"], "dcv_5_2", "How a 5/2-Way Directional Control Valve Moves Air", [
        "Overview: A 5/2-way DCV has 5 main ports (1 Supply, 2 & 4 Working, 3 & 5 Exhaust) and 2 switching boxes (Extend & Retract).",
        "Step 1 — Rest / Retract Position (Pilot 12 ON): Supply port 1 connects to working port 2 (fills rod end → pulls cylinder IN). Cap end air vents out port 4 → exhaust port 5.",
        "Step 2 — Extend Position (Pilot 14 ON): Supply port 1 connects to working port 4 (fills cap end → pushes cylinder OUT). Rod end air vents out port 2 → exhaust port 3.",
        "Memory Trick: Pilot 14 connects 1→4 (Extend)! Pilot 12 connects 1→2 (Retract)! Odd ports = supply/exhaust; even ports = working outputs.",
        "Advantage over 4/2: Two SEPARATE exhaust ports (3 & 5) let you control extend and retract speeds independently!",
        "Common Trap (Signal Overlap): If BOTH pilot 14 and 12 stay pressurized at the same time on a bistable valve, the spool freezes in place!",
    ]),
    (["tandem", "double force", "two piston"], "cylinder", "How a Tandem Double-Acting Cylinder Works", [
        "Overview: Two double-acting pistons share ONE common rod inside a longer barrel.",
        "Airflow Extend: Compressed air enters BOTH cap-end chambers (A1 and A2) simultaneously → pushes both pistons together → ~1.9–2× force!",
        "Airflow Retract: Air enters BOTH rod-end chambers (B1 and B2) simultaneously → pulls the assembly back.",
        "Why Use It: When a machine frame is too narrow for a bigger-bore cylinder, adding length instead of width doubles clamping thrust!",
        "Trade-Off: Slightly longer barrel and ~2× air consumption per stroke.",
    ]),
    (["meter-out", "meter out", "meter-in", "speed control", "throttle", "stick-slip"], "meter_out", "Why Meter-Out Beats Meter-In in Pneumatics", [
        "Overview: Speed control restricts fluid rate using a one-way flow control valve (variable throttle + parallel bypass check valve).",
        "Meter-In: Throttles air ENTERING the cylinder. Problem: air is compressible — if load friction drops, pressurized air expands suddenly and the piston lunges jerkily (stick-slip)!",
        "Meter-Out (Preferred!): Throttles air EXITING the cylinder. Keeps the piston sandwiched between driving supply air and a steady exhaust back-pressure cushion → silky smooth motion!",
        "Check Valve Direction: Point the check valve so air going INTO the chamber bypasses freely, while air LEAVING is forced through the needle restriction.",
        "Hydraulic Warning: On heavy pulling loads, meter-out intensifies rod-end pressure — always check rod seal pressure rating!",
    ]),
    (["pascal", "lift", "car jack", "force multiply"], "pascal", "Pascal's Law & Force Multiplication Explained", [
        "Core Principle: Pressure applied to an enclosed static liquid transmits undiminished in every direction (P = F / A).",
        "How It Multiplies Force: Push a small piston (A₁ = 10 cm²) with 100 N → creates P = 10 bar everywhere inside the oil → pushes up a big piston (A₂ = 100 cm²) with 1,000 N (10× stronger!).",
        "Energy Conservation Trade-Off: Nothing is free! Pushing the small piston DOWN 10 cm moves the big piston UP only 1 cm.",
        "Key Formula: F_ext = P × (πD²/4)  |  F_ret = P × π(D²−d²)/4.",
        "Real Life: Hydraulic car jacks, excavator arms, aircraft landing gear, CNC lathe chucks.",
    ]),
    (["frl", "filter", "regulator", "lubricator", "air prep", "moisture"], "frl", "FRL Compressed Air Preparation Unit", [
        "Stage 1 — Filter (F): Spins air to fling out water droplets and traps rust/dust down to 5–40 μm.",
        "Stage 2 — Regulator (R): Holds rock-steady downstream pressure (e.g., 6.0 bar) even when shop header fluctuates 7–9 bar.",
        "Stage 3 — Lubricator (L): Injects a tiny mist of oil into fast moving spools — SKIP in food/pharma/cleanroom or modern pre-lubricated ISO cylinders!",
        "Why It Matters: A 10 HP compressor makes ~15–25 liters of water per day in humid Indian monsoon weather — skipping filtration ruins valves within weeks!",
        "Standards: Air quality classes defined by ISO 8573-1.",
    ]),
    (["cavitation", "aeration", "bubble", "pump noise"], "frl", "Cavitation vs. Aeration — Causes & Fixes", [
        "Cavitation: Happens when pump suction pressure drops BELOW the oil's vapor pressure. Vapor bubbles form and violently implode on steel gear/piston surfaces — sounds like gravel in a blender!",
        "Root Causes of Cavitation: Clogged suction strainer, oil too thick at cold start, undersized suction pipe (v > 1.2 m/s), or tank air breather blocked.",
        "Aeration: External air sucked in through leaky shaft seals or splashing return lines → causes spongy, jerky cylinder motion & foaming.",
        "Prevention: Keep suction hose short & wide, replace clogged strainers, warm oil gently before high load, and keep oil tank return pipe submerged!",
    ]),
    (["accumulator", "bladder", "nitrogen", "p0", "precharge"], "accumulator", "Gas-Loaded Hydraulic Accumulator Explained", [
        "What It Is: A rechargeable hydraulic battery storing incompressible oil energy against compressed dry Nitrogen (N₂) behind a bladder/piston/diaphragm.",
        "SAFETY RULE: NEVER charge with Oxygen or shop air — violent diesel-effect explosion hazard with hot oil!",
        "Pre-Charge Rule: Set p₀ = 0.8 to 0.9 × p_min (checked with oil side completely drained to 0 bar).",
        "Gas Laws: Fast emergency burst (< 1 min) → Adiabatic n = 1.4. Slow thermal/leakage buffer → Isothermal n = 1.0.",
        "5 Uses (UNIT-4 PDF): Auxiliary power burst, leakage compensator, emergency blackout shutdown, shock/waterhammer absorber, thermal expansion compensator!",
    ]),
    (["pump", "gear", "vane", "piston", "swash"], "pump_families", "Hydraulic Pump Families Compared", [
        "Golden Rule: Positive-displacement pumps create FLOW (L/min) — load resistance creates PRESSURE (bar)!",
        "External Gear Pump: Tough, cheap, compact, up to 250 bar, η ≈ 75–85% (best for presses & mobile loaders).",
        "Balanced Vane Pump: Very quiet, low pressure ripple, up to 175 bar, η ≈ 80–87% (great for indoor machine tools).",
        "Axial Piston (Swash-Plate): Highest efficiency (>90%), up to 420 bar, variable flow by tilting swash-plate (excavators & aerospace!).",
        "Key Formula: Q_th = (V_d × n) / 1000 [L/min]  |  T_th = (V_d × ΔP) / (20π) [N·m].",
    ]),
    (["center", "neutral", "tandem", "open", "closed", "float", "4/3", "5/3"], "neutral_centers", "All 4 Neutral Center Positions (4/3 & 5/3 DCVs)", [
        "Closed Center: Blocks ALL ports (P, A, B, T). Rigidly locks load mid-stroke, but requires pump relief/unloading so fixed pump doesn't overheat!",
        "Open Center: Links P, A, B, and T together. Unloads pump lightly, cylinder coasts freely.",
        "Tandem Center ★: Connects P → T (unloads fixed pump!) while blocking A & B (holds cylinder steady!). Classic excavator choice!",
        "Float Center: Blocks P while venting A & B → T. Lets external gravity/operator forces move the cylinder freely (snow plows, lawn mowers).",
    ]),
    (["shuttle", "dual", "and", "or", "logic", "quick exhaust", "qev", "check"], "logic", "Non-Return, Logic & Quick Exhaust Valves", [
        "Check Valve: Passes flow freely one way; blocks reverse completely.",
        "Pilot-Operated Check (POC): Adds pilot port X to unlock reverse flow — ideal for leak-free vertical holding.",
        "Shuttle Valve (OR Gate): Outputs air if Button A OR Button B is pressed (ball blocks the dead side).",
        "Dual-Pressure Valve (AND Gate): Outputs air ONLY if Button A AND Button B are pressed together (two-hand press safety!).",
        "Quick Exhaust Valve (QEV): Mounted directly on cylinder port to dump exhaust locally through large port 3 — boosts speed up to 2×!",
    ]),
    (["latch", "relay", "dominant", "24v", "stop", "start", "k1"], "ladder", "24V DC Dominant-OFF Relay Latching Explained", [
        "Why 24V DC: Shock-safe SELV voltage, zero AC hum, matches industrial sensors & PLC I/O.",
        "How Seal-In Works: Tap START (NO) → Coil K1 energizes → K1's own NO contact closes in parallel with START → keeps K1 ON after you release START!",
        "Dominant-OFF Safety Rule: Wire NC STOP (11–12) in series OUTSIDE the START + K1 parallel branch. If START jams or both buttons are pressed, STOP ALWAYS wins!",
        "IEC 60617 Contact Numbers: A1–A2 = Coil, 13–14 = NO contact, 11–12 = NC contact.",
        "Boolean Formula: K1 = (NOT STOP) AND (START OR K1_prev).",
    ]),
    (["cascade", "overlap", "sequence", "a+b+", "plc", "scan", "cycle"], "cascade", "Signal Overlap, Cascade Split & PLC Scan Cycle", [
        "Why Signal Overlap Happens: In A+ B+ B− A−, cylinder B must retract right after extending while limit switch a1 is STILL holding pilot 14 ON — both 14 & 12 push together and the spool freezes!",
        "Cascade Fix: Split right before any letter repeats → Group 1: (A+ B+) | Group 2: (B− A−). Number of reversing memory valves = Groups − 1!",
        "3-Cylinder Example: A+ B+ | B− C+ | C− A− → 3 Groups → 2 reversing 5/2 valves.",
        "PLC Scan Cycle (IEC 61131-3): Every ~2–10 ms: (1) Read Inputs DI/AI → (2) Execute Ladder/ST → (3) Write Outputs DO/AO → (4) Diagnostics.",
        "VirtualIOBus Advantage: Decoupling physics from control lets relay logic or a full PLC run the exact same cylinder simulation!",
    ]),
]


def generate_context_questions(topic: str) -> list[dict[str, Any]]:
    """
    Mode A: Given ANY topic, generate 3 targeted Pneumatics / Hydraulics /
    Automation practice questions (specific to our domain, NO API key needed!).
    """
    clean_t = topic.strip() or "5/2 directional control valve"
    t_low = clean_t.lower()
    wiki = fetch_wikipedia_summary(f"{clean_t} hydraulic pneumatic engineering")
    extra_def = ""
    if wiki.get("ok") and wiki.get("summary"):
        sents = re.split(r"(?<=[.!?])\s+", wiki["summary"].strip())
        extra_def = " ".join(sents[:2])

    # Extract domain-specific context if matched
    matched_pts = None
    for kws, _dk, _title, pts in TOPIC_KB:
        if any(k in t_low for k in kws):
            matched_pts = pts
            break

    base_ans = extra_def or (matched_pts[0] + " " + matched_pts[1] if matched_pts else f"{clean_t} controls or converts pressurized fluid energy inside a pneumatic or hydraulic circuit to produce safe, repeatable mechanical work.")
    flow_ans = (matched_pts[1] + " " + matched_pts[2]) if matched_pts and len(matched_pts) > 2 else f"Supply fluid enters the inlet port of {clean_t}, acts across the internal piston/spool/poppet according to pressure difference ΔP, and spent fluid exits through the exhaust or tank return port."
    kw_core = [w.lower() for w in re.findall(r"[A-Za-z]{4,}", clean_t)][:3] + ["pressure", "flow|air|oil", "port|valve|cylinder"]

    return [
        {
            "topic": f"{clean_t.title()} — Core Concept",
            "question": f"[Fluid Power] In your own words, what is '{clean_t}' and what problem does it solve in a pneumatic or hydraulic system?",
            "model_answer": base_ans,
            "keywords": kw_core[:5],
        },
        {
            "topic": f"{clean_t.title()} — Air/Oil Path",
            "question": f"[Air/Oil Flow] Trace how compressed air or hydraulic oil moves through '{clean_t}' during operation (mention inlet, action & exhaust/return).",
            "model_answer": flow_ans,
            "keywords": ["supply|inlet|enter", "exhaust|return|tank|out", "pressure|flow", "port|piston|spool"],
        },
        {
            "topic": f"{clean_t.title()} — Safety & Real Use",
            "question": f"[Application & Safety] Give one real industrial machine using '{clean_t}' and one mistake/safety rule engineers must watch out for.",
            "model_answer": (matched_pts[-1] + " Common applications include CNC fixtures, factory assembly lines, excavators, and packaging machines." if matched_pts else f"Check ISO 4413 (hydraulic) / ISO 4414 (pneumatic) pressure ratings, cleanliness, and safe energy isolation before servicing '{clean_t}'."),
            "keywords": ["safety|iso|mistake|trap|leak|overlap|pressure", "machine|cnc|press|excavator|factory|assembly"],
        },
    ]


def answer_any_question(question: str) -> dict[str, Any]:
    """
    Mode B: User asks ANY fluid power / automation question -> returns a long,
    clear, point-wise explanation PLUS the best matching labeled diagram!
    """
    q_low = question.lower().strip()
    best_score = -1
    best_entry = TOPIC_KB[0]
    for entry in TOPIC_KB:
        kws = entry[0]
        score = sum(2 if k in q_low else 0 for k in kws)
        if score > best_score:
            best_score = score
            best_entry = entry

    _kws, diag_key, title, pts = best_entry
    source_note = "FluidLab Studio Engineering Knowledge Base"

    # Enrich live with free Wikipedia / DuckDuckGo if user has internet!
    live_extra = ""
    wiki = fetch_wikipedia_summary(f"{question} hydraulic pneumatic")
    if wiki.get("ok") and wiki.get("summary"):
        live_extra = wiki["summary"]
        source_note += f"  +  Live Wikipedia ({wiki.get('title', '')})"
    else:
        ddg = fetch_ddg_instant(question)
        if ddg.get("ok") and ddg.get("abstract"):
            live_extra = ddg["abstract"]
            source_note += "  +  Live DuckDuckGo"

    return {
        "title": title,
        "diagram_key": diag_key,
        "points": pts,
        "live_extra": live_extra,
        "source_note": source_note,
    }
