"""
Dedicated, standalone Standards Reference page!
Keeps all ISO / BIS / IEC port maps, terminal numbers, ISO VG grades, and
safety codes neatly in ONE place — so the basic learning modules stay clean,
friendly, and jargon-free!
"""

from __future__ import annotations

from PyQt6.QtWidgets import (
    QFrame,
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)


def _make_table(headers: list[str], rows: list[list[str]]) -> QTableWidget:
    tw = QTableWidget(len(rows), len(headers))
    tw.setHorizontalHeaderLabels(headers)
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            tw.setItem(r_i, c_i, QTableWidgetItem(val))
    tw.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
    tw.setMinimumHeight(min(280, 42 + 32 * len(rows)))
    return tw


def build_standards_widget() -> QWidget:
    host = QWidget()
    lay = QVBoxLayout(host)
    lay.setContentsMargins(26, 20, 26, 28)
    lay.setSpacing(16)

    t = QLabel("📏  Standards Reference (All in One Clean Place!)")
    t.setObjectName("Title")
    sub = QLabel(
        "We moved all technical code numbers out of the beginner lessons so learning stays simple & clear! "
        "Use this page whenever you wire real labs, read factory drawings, or revise for BIS/ISO/IEC exams."
    )
    sub.setObjectName("Muted")
    sub.setWordWrap(True)
    lay.addWidget(t)
    lay.addWidget(sub)

    # 1. Master BIS / ISO / IEC Table
    c1 = QFrame(); c1.setObjectName("Card")
    l1 = QVBoxLayout(c1); l1.setContentsMargins(18, 14, 18, 14)
    l1.addWidget(QLabel("<b>1. Indian (BIS) vs. International (ISO / IEC) Standards</b>"))
    l1.addWidget(_make_table(
        ["International", "Indian Standard (BIS)", "What It Covers"],
        [
            ["ISO 1219-1 / 1219-2", "IS 7513", "Fluid power graphic symbols & circuit diagrams"],
            ["ISO 5599", "IS 12994", "Pneumatic valve port numbering (1, 2, 3, 4, 5, 12, 14)"],
            ["ISO 1219 (Hydraulic)", "IS 7513", "Hydraulic valve port lettering (P, T, A, B, X, Y, L)"],
            ["IEC 60617", "IS 12032", "Electrical control symbols, relays & contact numbers"],
            ["ISO 3448", "IS 9466", "Industrial oil viscosity grades (ISO VG @ 40 °C)"],
            ["ISO 4413 / ISO 4414", "BIS Safety", "Safety rules for hydraulic & pneumatic machines"],
            ["ISO 8573-1", "—", "Compressed air purity classes (dust : water : oil)"],
            ["ISO 4406", "—", "Hydraulic oil cleanliness particle codes (e.g. 18/16/13)"],
            ["IEC 61131-3", "—", "PLC programming languages (LD, FBD, ST, SFC) & scan cycle"],
        ],
    ))
    lay.addWidget(c1)

    # 2. Port Numbering vs Lettering
    c2 = QFrame(); c2.setObjectName("Card")
    l2 = QVBoxLayout(c2); l2.setContentsMargins(18, 14, 18, 14)
    l2.addWidget(QLabel("<b>2. Valve Port Codes (Used in Simulator Lab & Real Hardware)</b>"))
    l2.addWidget(_make_table(
        ["Function", "Pneumatic (ISO 5599 / IS 12994)", "Hydraulic (ISO 1219)"],
        [
            ["Pressure Supply IN", "1", "P"],
            ["Working Output (Extend)", "4 (or 2 on 3/2 valve)", "A"],
            ["Working Output (Retract)", "2", "B"],
            ["Exhaust / Return to Tank", "3, 5", "T (T1, T2)"],
            ["Pilot Signal (Extend)", "14 (connects 1 → 4)", "X"],
            ["Pilot Signal (Retract)", "12 (connects 1 → 2)", "Y"],
            ["External Valve Drain", "L", "L"],
        ],
    ))
    lay.addWidget(c2)

    # 3. Electrical Terminal Numbering (moved out of L4 basics!)
    c3 = QFrame(); c3.setObjectName("Card")
    l3 = QVBoxLayout(c3); l3.setContentsMargins(18, 14, 18, 14)
    l3.addWidget(QLabel("<b>3. Electrical Relay & Contact Terminal Numbers (IEC 60617 / IS 12032)</b>"))
    l3.addWidget(_make_table(
        ["Component Part", "Terminal Digits", "Easy Meaning"],
        [
            ["Relay / Solenoid Coil", "A1 – A2", "Power input (+24V to A1, 0V to A2)"],
            ["Normally Open (NO) Contact", "13–14, 23–24, 33–34", "Open at rest; closes when coil turns ON"],
            ["Normally Closed (NC) Contact", "11–12, 21–22, 31–32", "Closed at rest; opens when coil turns ON"],
            ["Time-Delay NO (TON)", "67–68", "Closes after preset delay time expires"],
            ["Time-Delay NC (TON)", "55–56", "Opens after preset delay time expires"],
        ],
    ))
    lay.addWidget(c3)

    # 4. Wire colors + ISO VG quick note
    c4 = QFrame(); c4.setObjectName("CardAlt")
    l4 = QVBoxLayout(c4); l4.setContentsMargins(18, 14, 18, 14)
    l4.addWidget(QLabel("<b>4. Quick Control-Panel Wire Colors (IEC 60204-1) &amp; Safety Rules</b>"))
    for line in [
        "•  +24V DC control supply: Dark Blue   |   0V DC return: Blue with White stripe   |   Earth (PE): Green / Yellow.",
        "•  ISO 4413 (Hydraulics): Always fit an un-bypassable relief valve, use cardboard (never hands!) to check pinhole leaks, and charge accumulators with dry Nitrogen (N₂) ONLY.",
        "•  ISO 4414 (Pneumatics): Fit a lockable shut-off & dump valve (LOTO) and exhaust mufflers to stay below 80 dBA.",
    ]:
        lb = QLabel(line); lb.setWordWrap(True); lb.setStyleSheet("font-size: 13.5px;"); l4.addWidget(lb)
    lay.addWidget(c4)
    lay.addStretch()
    return host
