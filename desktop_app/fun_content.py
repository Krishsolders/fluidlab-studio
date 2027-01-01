"""
Friendly, jargon-free learning layer enriching every module in data/seed/curriculum.json:
- "TL;DR in 10 Seconds" plain-English hook
- Everyday analogy so engineering actually clicks!
- Plain-English formula decoder (instead of raw intimidating LaTeX!)
- Short-answer typed practice questions with model answers + keyword rubrics
"""

from __future__ import annotations

import re
from typing import Any

MODULE_GUIDES: dict[str, dict[str, Any]] = {
    "l1-m1": {
        "emoji": "💪",
        "tldr": "Small push on a tiny piston + trapped oil = huge lifting force on a big piston!",
        "analogy": "Imagine squeezing a sealed toothpaste tube — pressure spreads everywhere inside immediately. In a hydraulic car jack, your hand pushes a skinny piston down, and the exact same pressure pushes up on a wide piston to lift a 1.5-ton car!",
        "try_it": "Open Quick Calculators → Pascal's Law, set Pressure = 100 bar and double Bore D from 40 mm to 80 mm. Watch Force jump by 4×!",
    },
    "l1-m2": {
        "emoji": "🌊",
        "tldr": "Squeeze a hose narrower and fluid speeds up — but wastes pressure as heat!",
        "analogy": "Put your thumb over the end of a garden hose. Same amount of water leaves every second (Q), so through the tiny gap it shoots out super fast (v). Valves work the exact same way!",
        "try_it": "Open Continuity Calculator and halve pipe diameter from 16 mm to 8 mm — watch velocity shoot up 4×!",
    },
    "l1-m3": {
        "emoji": "🍯",
        "tldr": "Viscosity is oil 'thickness'. ISO VG 46 tells you its exact flow feel at 40 °C.",
        "analogy": "Honey pours slowly (high viscosity, laminar/smooth); water splashes wildly (low viscosity, turbulent). Too thick in winter starves the pump; too thin in summer leaks past seals!",
        "try_it": "Open Reynolds & ISO VG Calculator and flip between VG 22 and VG 100 to watch the green/red flow bar shift.",
    },
    "l1-m4": {
        "emoji": "🛡️",
        "tldr": "Clean dry air (FRL) + never starving the pump (cavitation) keeps machines safe & happy.",
        "analogy": "Cavitation is like sipping a thick milkshake too hard until bubbles pop inside the straw — except those bubbles implode violently enough to chew holes in solid steel!",
        "try_it": "Check Level 1 MCQs to verify why ISO 4414 requires a lockable dump valve before anyone touches a machine.",
    },
    "l2-m1": {
        "emoji": "🚦",
        "tldr": "DCVs are traffic cops for fluid. Numbers (1,2,3,4,5) = air; Letters (P,T,A,B) = oil!",
        "analogy": "A 5/2 valve is simply a 5-door hallway with a sliding wall that has 2 positions: either open the left lane to push the cylinder out, or cross the lanes to pull it back!",
        "try_it": "In Simulator Lab, hit the Notation button to flip live between ISO 5599 numbers and ISO 1219 letters.",
    },
    "l2-m2": {
        "emoji": "❤️",
        "tldr": "Pumps are the heart (make flow, NOT pressure — load makes pressure!), cylinders are the muscles.",
        "analogy": "A water pump doesn't magically have 200 bar inside it — pressure only climbs when the flow meets resistance (like lifting a heavy dump truck bed).",
        "try_it": "Compare gear (tough & cheap), vane (quiet), and axial piston (super efficient & variable) pumps in the card above.",
    },
    "l2-m3": {
        "emoji": "🧠",
        "tldr": "Air can do logic without electricity! Shuttle = OR, Dual-Pressure = AND.",
        "analogy": "Want to ring a doorbell from the front OR back gate? That's a Shuttle valve. Want a punch press to fire ONLY when BOTH hands are safely on buttons? That's a Dual-Pressure AND valve!",
        "try_it": "Quick Exhaust Valves work like pulling the plug right at the tub instead of draining down a mile-long garden hose.",
    },
    "l2-m4": {
        "emoji": "🔋",
        "tldr": "Relief valves save pumps from blowing up; N₂ accumulators are hydraulic batteries.",
        "analogy": "A bladder accumulator is a balloon filled with nitrogen inside a steel bottle. Pump extra oil in → squeezes the balloon. Need a sudden burst of power? The balloon snaps back and shoots the oil out!",
        "try_it": "Golden rule: ALWAYS dry Nitrogen (N₂) — NEVER oxygen (instant diesel explosion hazard!).",
    },
    "l3-m1": {
        "emoji": "🎚️",
        "tldr": "Pinch the air coming OUT (meter-out) instead of going in so the piston glides smoothly!",
        "analogy": "Ever pushed a sticky shopping cart? If you push lightly from behind (meter-in), it lurches forward whenever a wheel unsticks. Holding a gentle brake on the front (meter-out) keeps speed silky smooth.",
        "try_it": "Open Simulator Lab → 'Meter-Out Speed Control' and drag the Meter-Out slider from 20% to 100%!",
    },
    "l3-m2": {
        "emoji": "📞",
        "tldr": "Big cylinder? Don't shove huge air through a tiny button — send a small pilot signal instead!",
        "analogy": "It's like flipping a tiny light switch (pilot) that tells a heavy-duty power relay (main DCV) to turn on a giant factory motor.",
        "try_it": "Remember: Pilot port 14/X extends; Pilot port 12/Y retracts.",
    },
    "l3-m3": {
        "emoji": "⚡",
        "tldr": "Regenerative = faster empty approach; Sequence = clamp first, then drill!",
        "analogy": "In a regenerative circuit, exhausted rod-side oil joins the pump flow into the big end — kind of like recycling downhill momentum to zip forward fast before pressing hard.",
        "try_it": "Notice counterbalance valves keep vertical loads from dropping like a rock if a hose bursts!",
    },
    "l3-m4": {
        "emoji": "🤝",
        "tldr": "Two parallel cylinders never move evenly on their own — fluid is lazy and picks the easy side!",
        "analogy": "If you lift a dining table with two friends and one side is lighter, that side shoots up first. You need matched flow dividers or servo feedback to keep it level.",
        "try_it": "In series synchronization, matching Cylinder 1's ring area to Cylinder 2's cap area keeps strokes equal.",
    },
    "l4-m1": {
        "emoji": "🔒",
        "tldr": "24V DC is shock-safe! Put STOP outside the seal-in loop so STOP always wins.",
        "analogy": "Latching works like a toaster lever — tap START once, relay K1 holds its own power ON until someone taps STOP to break the circuit.",
        "try_it": "In Simulator Lab, toggle 'Dominant-OFF safety' ON and try holding START + STOP together — watch K1 stay safely OFF!",
    },
    "l4-m2": {
        "emoji": "🏷️",
        "tldr": "13–14 = Normally Open, 11–12 = Normally Closed, A1–A2 = Coil. Memorize that trio!",
        "analogy": "Cross-reference tables are just page numbers telling a technician: 'Hey, relay K1 lives on rung 1, and its switches appear on rungs 2 and 4.'",
        "try_it": "Flyback diodes across solenoid coils absorb nasty voltage spikes like a shock absorber on a bike.",
    },
    "l4-m3": {
        "emoji": "🧲",
        "tldr": "Spring-return valves reset on power loss (fail-safe); double-solenoid valves remember their spot!",
        "analogy": "Single-solenoid = doorbell button (let go, snaps back). Double-solenoid = classic wall light switch (flip once, stays there even after you walk away!).",
        "try_it": "That's why single-solenoid circuits need a latching relay K1 to act as their memory.",
    },
    "l4-m4": {
        "emoji": "⏱️",
        "tldr": "TON waits before turning ON (dwell/hold); CTU counts cycles and stops the batch automatically!",
        "analogy": "Think of a microwave timer: press go (trigger), wait 5 seconds of heat-sealing (TON dwell), then beep and release!",
        "try_it": "Electro-pneumatics and PLC automation both use TON + CTU together to run e.g. 'press 3 times, hold 5 s each, then stop'.",
    },
    "l5-m1": {
        "emoji": "💥",
        "tldr": "When pilot 14 and pilot 12 BOTH push a valve at the same time, the spool freezes = Signal Overlap!",
        "analogy": "Picture two stubborn kids pushing opposite sides of a swinging door with equal force — nobody gets through!",
        "try_it": "Click the red 'Inject Overlap (14 & 12)' button in Simulator Lab to see the live conflict alarm!",
    },
    "l5-m2": {
        "emoji": "🪜",
        "tldr": "Split repeating letters into groups (A+ B+ | B− A−). You always need (Groups − 1) memory valves!",
        "analogy": "Cascade groups work like passing a baton in a relay race — only one team's lane has air pressure at a time, so opposing runners can never collide!",
        "try_it": "Load 'A+ B+ B− A− Cascade Sequence' in Simulator Lab and watch K1/K2 hand off cleanly!",
    },
    "l5-m3": {
        "emoji": "🎈",
        "tldr": "Fast discharge? Use adiabatic n = 1.4. Slow thermal/leakage buffer? Use isothermal n = 1.0.",
        "analogy": "Squeeze a bike pump fast and it gets hot (adiabatic — heat can't escape in time). Squeeze super slowly and temperature stays steady (isothermal).",
        "try_it": "Test the Accumulator Calculator with 2 L usable oil between 80–140 bar!",
    },
    "l5-m4": {
        "emoji": "🤖",
        "tldr": "PLCs scan in a neat loop: Read Inputs → Run Ladder → Write Outputs → Repeat in ~2 ms!",
        "analogy": "Imagine a super-fast referee checking every sensor clipboard (DI), deciding the rules (Ladder), and flipping every solenoid switch (DO) 500 times a second.",
        "try_it": "Our Rust workspace keeps fluid-core behind VirtualIOBus so an IEC 61131-3 PLC engine can plug right in later!",
    },
}


# Readable plain-text conversion for LaTeX strings so native PyQt6 displays crystal-clear formulas!
def latex_to_readable(latex: str) -> str:
    s = latex
    # Replace \text{...} safely first
    s = re.sub(r"\\text\{([^{}]*)\}", r"\1", s)
    # Replace \frac{A}{B} handling nested brackets/braces iteratively
    def _replace_fracs(txt: str) -> str:
        out = []
        i = 0
        while i < len(txt):
            if txt.startswith("\\frac{", i):
                i += 6
                depth = 1
                num_start = i
                while i < len(txt) and depth > 0:
                    if txt[i] == "{":
                        depth += 1
                    elif txt[i] == "}":
                        depth -= 1
                    i += 1
                num = _replace_fracs(txt[num_start:i - 1])
                if i < len(txt) and txt[i] == "{":
                    i += 1
                    depth = 1
                    den_start = i
                    while i < len(txt) and depth > 0:
                        if txt[i] == "{":
                            depth += 1
                        elif txt[i] == "}":
                            depth -= 1
                        i += 1
                    den = _replace_fracs(txt[den_start:i - 1])
                    out.append(f"({num} / {den})")
                else:
                    out.append(num)
            else:
                out.append(txt[i])
                i += 1
        return "".join(out)

    s = _replace_fracs(s)
    replacements = [
        (r"\left", ""),
        (r"\right", ""),
        (r"\qquad", " "),
        (r"\quad", " "),
        (r"\,", " "),
        (r"\!", ""),
        (r"\cdot", " × "),
        (r"\times", " × "),
        (r"\pi", "π"),
        (r"\rho", "ρ"),
        (r"\mu", "μ"),
        (r"\nu", "ν"),
        (r"\eta", "η"),
        (r"\Delta", "Δ"),
        (r"\ge", " ≥ "),
        (r"\le", " ≤ "),
        (r"\approx", " ≈ "),
        (r"\implies", " ⇒ "),
        (r"\iff", " ⇔ "),
        (r"\land", " AND "),
        (r"\propto", " ∝ "),
        (r"\ddot{x}", "a (accel)"),
        (r"\overline{STOP}", "NOT STOP"),
        (r"\tfrac{1}{2}", "½"),
        (r"\ln", "ln"),
    ]
    for old, new in replacements:
        s = s.replace(old, new)
    s = re.sub(r"\\sqrt\{([^{}]*)\}", r"√(\1)", s)
    s = re.sub(r"_\{([^{}]*)\}", r"_\1", s)
    s = re.sub(r"\^\{([^{}]*)\}", r"^\1", s)
    s = s.replace("^2", "²").replace("^3", "³").replace("^4", "⁴").replace("^5", "⁵")
    s = s.replace("{", "").replace("}", "").replace("\\", "")
    s = re.sub(r"\s{2,}", " ", s)
    return s.strip()


# Typed short-answer engineering practice questions (graded offline OR online via AI tutor!)
SHORT_ANSWER_QUESTIONS: list[dict[str, Any]] = [
    {
        "id": "sa-1",
        "level": 1,
        "topic": "Pascal's Law & Hydraulic Force",
        "question": "In your own words, why can a hydraulic jack lift a heavy car with only a small push on the hand lever?",
        "model_answer": (
            "By Pascal's Law, pressure applied to a confined liquid spreads equally in all directions "
            "(P = F / A). Because the output piston has a much larger area than the input piston, the "
            "same pressure multiplies into a much bigger lifting force — while trading distance (the "
            "small piston moves farther than the big piston)."
        ),
        "keywords": ["pascal", "pressure", "area", "force", "equal|undiminished|every direction"],
    },
    {
        "id": "sa-2",
        "level": 1,
        "topic": "ISO VG 46 & Cavitation",
        "question": "What does 'ISO VG 46' mean on a hydraulic oil drum, and what happens if pump suction pressure drops too low?",
        "model_answer": (
            "ISO VG 46 (IS 9466 / ISO 3448) means the oil has a midpoint kinematic viscosity of 46 cSt "
            "(mm²/s ±10%) at 40 °C. If suction pressure drops below the oil's vapor pressure, cavitation "
            "occurs — vapor bubbles form and violently implode inside the pump, pitting metal parts."
        ),
        "keywords": ["46", "viscosity|cst", "40", "cavitation", "bubble|vapor"],
    },
    {
        "id": "sa-3",
        "level": 2,
        "topic": "ISO 5599 vs ISO 1219 Ports",
        "question": "Why do pneumatic and hydraulic valves use different port labels? Give 2 matching pairs (e.g., supply & pilot).",
        "model_answer": (
            "Pneumatics follows ISO 5599 / IS 12994 numeric ports while hydraulics follows ISO 1219 letter "
            "ports. Matching pairs: Supply 1 = P, Working ports 4/2 = A/B, Exhaust/Tank 3,5 = T, Pilot extend "
            "14 = X, and Pilot retract 12 = Y."
        ),
        "keywords": ["pneumatic", "hydraulic", "1|supply", "p", "14|12|exhaust|tank"],
    },
    {
        "id": "sa-4",
        "level": 3,
        "topic": "Meter-Out Speed Control",
        "question": "Why is meter-out preferred over meter-in speed control for pneumatic cylinders moving changing loads?",
        "model_answer": (
            "Meter-out throttles exhaust air leaving the cylinder rather than air entering it. This traps a "
            "stabilizing back-pressure cushion on the exhaust side so the piston moves smoothly without jerky "
            "stick-slip lunging when load friction drops."
        ),
        "keywords": ["exhaust", "back-pressure|back pressure|cushion", "smooth|stick-slip|jerk|lung"],
    },
    {
        "id": "sa-5",
        "level": 4,
        "topic": "Dominant-OFF Latching Safety",
        "question": "Where should you wire the NC STOP pushbutton in a 24V DC relay seal-in latch, and why?",
        "model_answer": (
            "Wire the NC STOP pushbutton in series outside (upstream of) the START + K1(NO) parallel branch. "
            "That creates a dominant-OFF safety latch: if both START and STOP are pressed together (or START "
            "sticks closed), STOP always breaks the coil power immediately."
        ),
        "keywords": ["series", "outside|upstream|before", "stop", "dominant", "safety|wins|de-energiz|off"],
    },
    {
        "id": "sa-6",
        "level": 5,
        "topic": "Signal Overlap & Cascade Method",
        "question": "Why does the sequence A+ B+ B− A− suffer from signal overlap, and how does the cascade method fix it?",
        "model_answer": (
            "In A+ B+ B− A−, cylinder B must retract immediately after extending while limit switch a1 is still "
            "physically pressed, keeping pilot 14 energized at the same time pilot 12 tries to switch B− (signal "
            "overlap). Splitting into 2 cascade groups (A+B+ | B−A−) with 1 reversing valve isolates conflicting "
            "pilot lines into separate supply manifolds."
        ),
        "keywords": ["overlap|conflict|opposing", "14", "12", "group|cascade", "reversing|isolat"],
    },
    {
        "id": "sa-7",
        "level": 5,
        "topic": "PLC Scan Cycle",
        "question": "List the main steps of a deterministic PLC scan cycle in order.",
        "model_answer": (
            "A PLC scans cyclically: (1) Read physical inputs into the Input Image table, (2) Execute the entire "
            "ladder/ST control program top-to-bottom, (3) Write the Output Image table to physical outputs "
            "(solenoids/lamps), and (4) Run internal diagnostics/communication housekeeping."
        ),
        "keywords": ["input", "execute|program|ladder|logic", "output", "cycle|repeat|housekeep"],
    },
]
