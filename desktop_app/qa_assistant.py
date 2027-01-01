"""
Typo-tolerant, 2-Mode Fluid Power Q&A Engine (NO API key needed!).
Covers ALL cylinders (telescopic, tandem, through-rod, rodless, impact, rotary,
single-acting, double-acting), ALL DCVs, valves, pumps, timers, counters,
cascade sequences & PLC concepts — plus honest live Google browser link &
Wikipedia/DuckDuckGo enrichment!
"""

from __future__ import annotations

import difflib
import re
from typing import Any

from .online_service import fetch_ddg_instant, fetch_openalex_papers, fetch_wikipedia_summary

# (keywords, diagram_key, title, point-wise explanation)
TOPIC_KB: list[tuple[list[str], str, str, list[str]]] = [
    (["race condition", "race", "hazard", "timing conflict", "simultaneous signal", "double trigger", "misstep"], None, "What Is a Race Condition in Pneumatics & Electro-Pneumatics?", [
        "Definition: A race condition happens when TWO competing signals (air pilots, roller limit switches, or relay contacts) change or arrive at nearly the same instant — so the circuit's behavior depends unpredictably on whichever signal wins by a few milliseconds!",
        "Classic Pneumatic Example (Opposing Pilots / Overlap): In A+ B+ B− A−, cylinder B must retract while limit switch a1 is still holding pilot 14 ON. As soon as b1 flips pilot 12 ON, both pilots race against each other on the 5/2 spool — causing chatter, mid-stroke stalling, or frozen deadlock.",
        "Classic Electro-Pneumatic Example (Relay Race): Two relays K1 and K2 toggle each other directly without interlocking or group separation — because mechanical relays take 5–20 ms to pull in/drop out, one relay briefly overlaps the other, skipping a step or energizing both solenoids 1M1 & 1M2 together!",
        "Why Compressed Air Makes It Worse: Air travels down tubes at finite acoustic/pressure-wave speed (delays depend on hose length & volume). A shorter 1 m hose beats a 4 m hose by tens of milliseconds, turning a circuit that worked in simulation into a random bug on the real machine!",
        "How Engineers Eliminate Race Conditions: (1) Group Isolation (Cascade method or Step-Counter) so conflicting pilots NEVER share power; (2) Electrical NC Interlocks (wire K2-NC in series with K1 and vice versa); (3) Edge-triggered One-Shots / latching relays; (4) Deterministic PLC scan cycle (reads all inputs together before executing logic!).",
        "Key Difference vs. Signal Overlap: Signal Overlap is the steady-state condition where both opposing pilots stay ON together; a Race Condition is the timing-sensitive hazard where two signals fight to switch first and create unpredictable outcomes.",
    ]),
    (["cushion", "end stroke", "end-stroke", "decelerat", "slam"], "cylinder", "End-Stroke Cushioning in Cylinders", [
        "What It Is: Built-in adjustable restriction near the last 10–25 mm of a cylinder stroke that traps a small pocket of exhaust air/oil to gently brake the piston before hitting the end cap.",
        "Why Needed: Without cushioning, fast moving loads slam metal-to-metal, creating loud noise, vibration, and cracked tie-rods/seals.",
        "How to Tune: Screw the cushion needle inward slowly until the piston glides silently into the end cap without bouncing.",
    ]),
    (["waterhammer", "pressure spike", "shock", "surge"], "accumulator", "Hydraulic Waterhammer & Pressure Spikes", [
        "What It Is: When a fast-moving column of oil hits a suddenly closed valve, its kinetic energy converts straight into a massive short pressure spike (can reach 2–3× normal pressure!).",
        "Damage: Splits hoses, blows O-rings, cracks valve manifolds, and breaks pressure gauges.",
        "Fixes: Install a small N₂ bladder accumulator close to the valve, use slower proportional ramp-down valves, or add a soft-shift spool.",
    ]),
    (["diesel effect", "burn seal", "charred oil", "ignition"], "frl", "Diesel Effect in Hydraulics", [
        "What It Is: When trapped air bubbles inside hydraulic oil are compressed super fast at high pressure, their temperature momentarily jumps past 800 °C — igniting oil vapor like a diesel engine!",
        "Symptoms: Blackened, burnt-smelling oil and scorched hard/cracked piston seals.",
        "Fixes: Bleed trapped air from highest cylinder points during commissioning and eliminate suction-line air leaks (aeration).",
    ]),
    (["hysteresis", "dead band", "dead-band", "override"], "pressure_valves", "Valve Hysteresis, Dead-Band & Pressure Override", [
        "Hysteresis: Difference in valve output/flow for the exact same input command when ramping UP vs. ramping DOWN (caused by spool friction & magnetic lag). Servo < 0.2%; Proportional 1–3%.",
        "Dead-Band: Small zero-input zone around center where a proportional spool slightly overlaps ports and produces zero flow (great for holding still, bad for ultra-fine tracking).",
        "Pressure Override: Difference between a relief valve's cracking pressure (first trickle) and full-flow pressure (15–30% on direct-acting; only 3–5% on pilot-operated compound relief!).",
    ]),
    (["telescopic", "multi-stage", "multistage", "stage", "dump truck", "sleeves"], "telescopic", "Telescopic Pneumatic / Hydraulic Cylinder & Applications", [
        "What It Is: A special cylinder made of 2 to 5 nested hollow tubes ('stages' or 'sleeves') that slide out one inside another — just like a pirate telescope or car radio antenna!",
        "Why Engineers Use It: It delivers a HUGE stroke length while folding down into a very SHORT retracted body (saves up to 60–70% mounting height!).",
        "How It Moves (Extend): Pressurized fluid (compressed air or hydraulic oil) enters the base cap port. The BIGGEST sleeve (Stage 1) has the largest area so it moves FIRST with maximum force. Once Stage 1 hits its stop, Stage 2 moves, then Stage 3 (smallest, fastest!).",
        "How It Moves (Retract): Single-acting telescopic cylinders retract using gravity or load weight (or internal springs for light pneumatic versions). Double-acting designs push fluid down internal channels to retract every stage in reverse.",
        "Force vs. Speed Trade-Off: Because each next sleeve is narrower (smaller area A), Force drops while Speed increases as the cylinder extends!",
        "Real-World Applications (Pneumatic & Hydraulic): Dump/tipper truck beds, hydraulic mobile cranes, scissor/aerial work lifts, garbage compactors, fire-truck ladders, telescopic factory pick-and-place arms, and theater stage lifts.",
        "Important Fact: Hydraulic telescopic cylinders dominate heavy loads (tonnes); pneumatic telescopic cylinders are used for lighter, compact, clean vertical lifts and door/gate actuators at 4–8 bar.",
    ]),
    (["single-acting", "single acting", "sac", "spring return"], "sac", "Single-Acting Cylinder (Spring Return) & Applications", [
        "What It Is: A cylinder driven by compressed air in ONE direction only; an internal coil spring pushes the piston back when air vents out.",
        "How Air Moves: Press valve → air enters cap port → pushes piston OUT against the spring. Release valve → cap port connects to exhaust → spring snaps piston BACK.",
        "Big Advantage: Uses roughly HALF the compressed air of a double-acting cylinder of the same size!",
        "Control Valve Needed: Simple 3/2-way NC spring-return valve.",
        "Applications: Light part clamping, stamping ejectors, labeling punches, diverter gates on conveyors.",
    ]),
    (["tandem", "two piston", "double force"], "tandem", "Tandem Double-Acting Cylinder & Applications", [
        "What It Is: Two double-acting pistons mounted on ONE common piston rod inside a longer barrel.",
        "How Air Moves: Extend fills BOTH cap chambers simultaneously (nearly 2× thrust!). Retract fills BOTH rod chambers together.",
        "Why Use It: When your machine frame is too narrow for a wide-bore cylinder — adds length instead of width!",
        "Applications: Compact sheet-metal punching, heavy workholding vises, multi-station presses.",
    ]),
    (["through-rod", "through rod", "double-rod", "double rod"], "through_rod", "Through-Rod (Double-Rod) Cylinder & Applications", [
        "What It Is: A cylinder whose piston rod sticks out equally from BOTH end caps.",
        "How Air/Oil Moves: Left port pushes right while right port exhausts (and vice versa). Both sides have the EXACT same annular area (A_p − A_r)!",
        "Big Advantage: Identical force AND identical speed in BOTH directions!",
        "Applications: Series hydraulic synchronization, grinder/shaper table reciprocation, dual-side pushers.",
    ]),
    (["rodless", "magnetic", "sealing band", "carriage"], "rodless", "Rodless Cylinder (Magnetic / Band) & Applications", [
        "What It Is: Has NO sticking-out rod — an internal piston moves an external carriage using strong magnets or a slotted steel sealing band.",
        "How Air Moves: Air enters the left end → internal piston slides right → drags outer carriage along with it while right end exhausts.",
        "Big Advantage: Saves nearly 50% machine space compared to a normal cylinder of the same stroke!",
        "Applications: Automatic sliding factory doors, packaging conveyors, gantry pick-and-place, CNC guards.",
    ]),
    (["impact", "high speed", "hammer", "surge"], "impact", "Impact Cylinder (High-Speed Punch) & Applications", [
        "What It Is: A pneumatic cylinder with an internal air surge reservoir above a baffle plate that releases pressure suddenly.",
        "How Air Moves: Air charges the upper chamber first, then suddenly floods the full piston face → explosive acceleration up to 5–10 m/s (10× faster than normal!).",
        "Applications: Sheet-metal piercing, riveting, part stamping, embossing using standard 6 bar shop air.",
    ]),
    (["rotary", "rack", "pinion", "torque", "angle"], "rotary", "Rack-and-Pinion Rotary Actuator & Applications", [
        "What It Is: A linear piston drives a toothed gear rack that meshes with a central pinion shaft.",
        "How Air/Oil Moves: Pressurizing the left side slides the rack right → spins the shaft clockwise (90°, 180°, or 360°). Pressurizing the right side reverses rotation.",
        "Big Advantage: Constant torque output through the entire rotation angle!",
        "Applications: Turning large industrial butterfly/ball valves, flipping parts on assembly lines, robotic wrist indexing.",
    ]),
    (["5/2", "five", "dcv", "spool", "port 14", "port 12"], "dcv_5_2", "How a 5/2-Way Directional Control Valve Moves Air", [
        "Overview: 5 main ports (1 Supply, 2 & 4 Working, 3 & 5 Exhaust) and 2 switching boxes (Extend & Retract).",
        "Extend (Pilot 14 ON): Supply 1 connects to working 4 (pushes cylinder OUT) while rod side vents 2 → 3.",
        "Retract (Pilot 12 ON): Supply 1 connects to working 2 (pulls cylinder IN) while cap side vents 4 → 5.",
        "Big Advantage over 4/2: Two separate exhaust ports let you set DIFFERENT extend and retract speeds!",
        "Conflict Warning: Never energize Pilot 14 and Pilot 12 together on a double-pilot valve — the spool locks!",
    ]),
    (["3/2", "three way", "pushbutton", "nc valve", "no valve"], "dcv_5_2", "3/2-Way Directional Control Valve (NC & NO)", [
        "Overview: 3 ports (1 Supply, 2 Output, 3 Exhaust) and 2 positions. Workhorse for single-acting cylinders & pilot signals.",
        "3/2 NC (Normally Closed): At rest, port 1 is blocked and port 2 exhausts to 3. Press button → 1 connects to 2!",
        "3/2 NO (Normally Open): At rest, port 1 feeds port 2 (air ON!). Press button → blocks 1 and vents 2 → 3 (air OFF — used for stop buttons!).",
        "Applications: Start/stop pneumatic pushbuttons, roller limit switches, and controlling single-acting cylinders.",
    ]),
    (["4/2", "4/3", "5/3", "center", "neutral", "tandem center", "float", "open center", "closed center"], "neutral_centers", "4/2, 4/3 & 5/3 Neutral Center Positions", [
        "Closed Center: Blocks P, A, B, T. Holds load rigidly mid-stroke (needs pump relief/unloading!).",
        "Open Center: Connects P, A, B, T together. Pump unloads lightly; cylinder coasts freely.",
        "Tandem Center: Connects P → T (unloads fixed pump!) while blocking A & B (holds load steady — excavator favorite!).",
        "Float Center: Blocks P while venting A & B → T so external gravity/forces move the cylinder freely.",
    ]),
    (["meter-out", "meter out", "meter-in", "speed control", "throttle", "stick-slip"], "meter_out", "Speed Control: Why Meter-Out Beats Meter-In", [
        "Meter-In: Restricts air entering the cylinder — compressible air expands if load drops, causing jerky stick-slip lunging!",
        "Meter-Out (Best for Pneumatics): Restricts exhaust air leaving the cylinder → creates a smooth back-pressure cushion that stops jumping!",
        "Check Valve Orientation: Free flow bypasses into the cylinder; exiting air is forced through the throttle needle.",
        "Hydraulic Note: Watch for pressure intensification on the rod side under heavy pulling loads!",
    ]),
    (["pascal", "lift", "car jack", "force multiply"], "pascal", "Pascal's Law & Force Multiplication", [
        "Core Law: Pressure applied to a confined static fluid spreads equally in all directions (P = F / A).",
        "Force Multiplier: Small force on small piston creates pressure P that pushes a much larger force out of a big piston (10× area = 10× force!).",
        "Distance Trade-Off: Moving the small piston DOWN 10 cm lifts the big piston UP only 1 cm (energy conserved!).",
        "Applications: Hydraulic jacks, presses, car brakes, aircraft landing gear, excavator booms.",
    ]),
    (["frl", "filter", "regulator", "lubricator", "air prep", "moisture"], "frl", "FRL Compressed Air Preparation Unit", [
        "Filter (F): Strips water droplets, rust, and dust down to 5–40 μm.",
        "Regulator (R): Maintains steady working pressure (e.g., 6.0 bar) even when supply fluctuates.",
        "Lubricator (L): Optional fine oil mist (SKIP in food/pharma or modern pre-lubricated ISO cylinders!).",
        "Fact: A 10 HP compressor in humid monsoon air condenses 15–25 liters of water every single day!",
    ]),
    (["cavitation", "aeration", "bubble", "pump noise"], "frl", "Cavitation vs. Aeration", [
        "Cavitation: Suction pressure drops below vapor pressure → vapor bubbles form and violently implode inside the pump, pitting steel surfaces!",
        "Aeration: Outside air leaks in through shaft seals or foaming return lines → jerky, spongy, noisy motion.",
        "Fixes: Keep suction lines wide & short (v ≤ 1.2 m/s), clean strainers, keep return pipes submerged below oil level.",
    ]),
    (["accumulator", "bladder", "nitrogen", "precharge"], "accumulator", "Gas-Loaded Hydraulic Accumulator", [
        "What It Is: Stores oil energy under pressure against compressed dry Nitrogen (N₂) behind a bladder, piston, or diaphragm.",
        "Safety Rule: ALWAYS use dry Nitrogen (N₂) — NEVER Oxygen (explosion hazard!).",
        "Pre-Charge: Set p₀ = 0.8–0.9 × p_min (with oil side drained to 0 bar).",
        "5 Uses: Auxiliary burst power, leakage compensation, emergency shutdown, shock absorption, thermal expansion control.",
    ]),
    (["pump", "gear", "vane", "piston", "swash"], "pump_families", "Hydraulic Pump Families Compared", [
        "Remember: Positive-displacement pumps create FLOW — load resistance creates PRESSURE!",
        "External Gear: Tough, cheap, up to 250 bar (~80% efficiency).",
        "Balanced Vane: Quiet, low ripple, up to 175 bar (~85% efficiency).",
        "Axial Piston (Swash-Plate): Variable flow, up to 420 bar, >90% efficiency!",
    ]),
    (["shuttle", "dual", "and valve", "or valve", "logic", "quick exhaust", "qev", "check"], "logic", "Check, Logic (AND/OR) & Quick Exhaust Valves", [
        "Check Valve: Allows flow one way only; blocks reverse completely.",
        "Shuttle Valve (OR): Output turns ON if EITHER button A OR button B is pressed.",
        "Dual-Pressure Valve (AND): Output turns ON ONLY when BOTH hands press buttons together (press safety!).",
        "Quick Exhaust Valve (QEV): Mounted directly at cylinder port to dump exhaust air locally → up to 2× faster return!",
    ]),
    (["latch", "relay", "dominant", "24v", "stop", "start", "k1"], "ladder", "24V DC Relay Latching (Simplified)", [
        "How It Works: Tap START once → relay K1 turns ON and closes its own holding switch so it stays ON even after you let go!",
        "Why STOP Goes First (Outside the Loop): Putting the STOP button outside the START/K1 loop guarantees STOP ALWAYS turns everything OFF safely — even if START gets stuck!",
        "Why 24V DC: Shock-safe low voltage that matches modern factory sensors and PLCs.",
    ]),
    (["timer", "ton", "tof", "tonr", "counter", "ctu", "ctd"], "solenoids_timers", "Timers (TON/TOF/TONR) & Counters (CTU/CTD)", [
        "TON (On-Delay): Waits Preset Time (e.g., 5 s dwell) after input turns ON before firing output Q.",
        "TOF (Off-Delay): Turns output ON immediately, then holds it ON for PT after input turns OFF.",
        "TONR (Retentive): Remembers elapsed time even if input pauses, until explicitly reset.",
        "CTU / CTD: Count UP rising pulses (0 → PV) or DOWN (PV → 0) to run an exact batch count of cylinder strokes!",
    ]),
    (["cascade", "overlap", "sequence", "a+b+", "plc", "scan"], "cascade", "Signal Overlap, Cascade Method & PLC Scan Cycle", [
        "Signal Overlap: Both extend and retract pilot signals stay ON together → valve freezes!",
        "Cascade Fix: Split sequence right before any letter repeats (e.g., A+ B+ | B− A−). Reversing valves needed = Groups − 1!",
        "Fact-Check Note: A+B+B−A− = 2 groups (1 valve). A+A−B+B−C+C− = 4 groups (3 valves) in pure cascade!",
        "PLC Scan Cycle: Repeats every ~2–10 ms: Read Inputs → Run Program → Write Outputs → Diagnostics.",
    ]),
]


def _fuzzy_score(q_tokens: list[str], keywords: list[str]) -> float:
    score = 0.0
    q_joined = " ".join(q_tokens)
    for kw in keywords:
        if " " in kw:
            if kw in q_joined:
                score += 4.0
        elif kw in q_tokens:
            score += 3.0
        else:
            # Typo tolerance: "pnumetic" -> "pneumatic", "telescpic" -> "telescopic"
            for qt in q_tokens:
                if len(qt) >= 4 and len(kw) >= 4:
                    ratio = difflib.SequenceMatcher(None, qt, kw).ratio()
                    if ratio >= 0.78:
                        score += 2.6 * ratio
                        break
    return score


def generate_context_questions(topic: str) -> list[dict[str, Any]]:
    clean_t = topic.strip() or "telescopic cylinder"
    q_toks = re.findall(r"[a-z0-9/\+\-]+", clean_t.lower())
    best = max(TOPIC_KB, key=lambda e: _fuzzy_score(q_toks, e[0]))
    pts = best[3] if _fuzzy_score(q_toks, best[0]) > 1.5 else None

    wiki = fetch_wikipedia_summary(f"{clean_t} hydraulic pneumatic engineering")
    extra_def = ""
    if wiki.get("ok") and wiki.get("summary"):
        sents = re.split(r"(?<=[.!?])\s+", wiki["summary"].strip())
        extra_def = " ".join(sents[:2])

    base_ans = extra_def or (pts[0] + " " + pts[1] if pts else f"{clean_t} controls or converts pressurized fluid energy in a pneumatic or hydraulic system.")
    flow_ans = (pts[2] if pts and len(pts) > 2 else f"Supply fluid enters the inlet port of {clean_t}, pushes the moving element via pressure difference, and spent fluid exits to exhaust or tank.")
    app_ans = (pts[-1] if pts else f"Widely used in manufacturing, cranes, presses, and automation rigs — check rated pressure and cleanliness before servicing.")
    kw_core = [w for w in q_toks if len(w) >= 4][:3] + ["pressure", "flow|air|oil", "port|cylinder|valve"]

    return [
        {
            "topic": f"{clean_t.title()} — Core Concept",
            "question": f"[Fluid Power] What is '{clean_t}' and why do engineers choose it over standard components?",
            "model_answer": base_ans,
            "keywords": kw_core[:5],
        },
        {
            "topic": f"{clean_t.title()} — How Air/Oil Moves",
            "question": f"[Flow Path] Trace how air or oil moves through '{clean_t}' during extension and retraction (or switching).",
            "model_answer": flow_ans,
            "keywords": ["inlet|enter|supply|extend", "exhaust|return|retract|out", "pressure|flow|stage"],
        },
        {
            "topic": f"{clean_t.title()} — Real Applications & Trade-Offs",
            "question": f"[Applications] List 2 real-world applications of '{clean_t}' and one limitation or safety check.",
            "model_answer": app_ans,
            "keywords": ["truck|crane|press|cnc|lift|door|clamp|safety|leak|pressure|force"],
        },
    ]


def answer_any_question(question: str) -> dict[str, Any]:
    q_clean = question.strip()
    q_toks = re.findall(r"[a-z0-9/\+\-]+", q_clean.lower())
    best_entry = TOPIC_KB[0]
    best_score = -1.0
    for entry in TOPIC_KB:
        sc = _fuzzy_score(q_toks, entry[0])
        if sc > best_score:
            best_score = sc
            best_entry = entry

    _kws, diag_key, title, pts = best_entry
    if best_score < 2.2:
        diag_key = None
        title = f"Answer: {q_clean}"
        pts = [
            "No exact offline card matched that exact phrase — see live web answer pasted below or click 'Open Full Answer on Google'!",
            "Tip: Try topics like 'race condition', 'telescopic cylinder', 'tandem cylinder', '5/2 valve', 'meter-out', 'FRL', 'cavitation', 'accumulator', 'waterhammer', or 'cascade'.",
        ]
        source_note = "Live Web Lookup"
    else:
        source_note = "FluidLab Engineering Knowledge Base"

    # Filter live web extras strictly for engineering relevance (NO off-topic marathon/medical results!)
    eng_re = re.compile(r"(pneumat|hydraul|valve|cylinder|piston|relay|plc|fluid|actuator|pressure|circuit|compressor|pump|solenoid|cascade)", re.I)
    live_blocks: list[str] = []
    wiki = fetch_wikipedia_summary(q_clean)
    if not wiki.get("ok") or not eng_re.search(wiki.get("summary", "")):
        wiki = fetch_wikipedia_summary(f"{q_clean} cylinder valve hydraulic pneumatic")
    if wiki.get("ok") and wiki.get("summary") and eng_re.search(wiki["summary"]) and (best_score < 2.2 or any(w in wiki["title"].lower() for w in q_toks if len(w) >= 4)):
        live_blocks.append(f"Wikipedia ({wiki.get('title', '')}):\n{wiki['summary']}")
        source_note += "  +  Wikipedia"
    ddg = fetch_ddg_instant(q_clean)
    if ddg.get("ok"):
        ddg_txt = ddg.get("abstract") or "\n• ".join(ddg.get("related", [])[:4])
        if ddg_txt and eng_re.search(ddg_txt):
            live_blocks.append(f"DuckDuckGo Quick Facts:\n{ddg_txt}")
            source_note += "  +  DuckDuckGo"
    papers = [pp for pp in fetch_openalex_papers(f"{q_clean} fluid power", limit=3) if eng_re.search(pp["title"])][:2]
    if papers:
        p_lines = "\n".join(f"• [{pp['year']}] {pp['title']} ({pp['url']})" for pp in papers)
        live_blocks.append(f"Related Engineering Papers (OpenAlex):\n{p_lines}")
        source_note += "  +  OpenAlex"

    return {
        "query": q_clean,
        "title": title,
        "diagram_key": diag_key,
        "points": pts,
        "live_extra": "\n\n".join(live_blocks),
        "source_note": source_note,
    }
