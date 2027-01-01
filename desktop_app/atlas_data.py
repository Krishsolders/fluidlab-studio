"""
Complete Visual Airflow & Component Atlas covering EVERY Cylinder & DCV
found in the user's UNIT-1 & UNIT-2 course PDFs — showing EXACTLY how air/oil
moves during extend, rest, and retract!
"""

from __future__ import annotations

import math
from typing import Any

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QBrush, QColor, QFont, QPainter, QPen, QPolygonF
from PyQt6.QtWidgets import QWidget

BLUE_F = QColor("#BAE6FD")
BLUE_S = QColor("#0284C7")
RED_F = QColor("#FECDD3")
RED_S = QColor("#E11D48")
AMBER_F = QColor("#FDE68A")
AMBER_S = QColor("#D97706")
GREEN_F = QColor("#BBF7D0")
GREEN_S = QColor("#059669")
INK = QColor("#0F172A")
SLATE = QColor("#475569")

ATLAS_ENTRIES: list[dict[str, Any]] = [
    # --- CYLINDERS (ALL 8 FROM UNIT-1 PDF!) ---
    {
        "id": "cyl_sac", "kind": "Cylinder", "name": "Single-Acting Cylinder (Spring Return)",
        "pdf_ref": "UNIT-1 L5", "air_in": "Port 1 (Cap End) pushes piston RIGHT against the spring.",
        "air_out": "Valve vents Port 1 → spring pushes piston LEFT, air exits via Port 3 (exhaust).",
        "points": [
            "Uses compressed air for power stroke in ONE direction only.",
            "Internal coil spring automatically returns piston when pressure drops.",
            "Uses ~50% less air than a double-acting cylinder of the same size!",
            "Real use: Simple part clamping, stamping ejectors, car-door locks.",
        ],
    },
    {
        "id": "cyl_dac", "kind": "Cylinder", "name": "Double-Acting Cylinder (Cushioned)",
        "pdf_ref": "UNIT-1 L5–L6", "air_in": "EXTEND: Air IN Port 4 (A) fills cap end → pushes rod RIGHT. Air in rod end vents out Port 2→3.",
        "air_out": "RETRACT: Air IN Port 2 (B) fills rod end → pulls rod LEFT. Air in cap end vents out Port 4→5.",
        "points": [
            "Powered in BOTH directions (no return spring).",
            "Extension force F_ext = P × A_p is stronger than retraction F_ret = P × (A_p − A_r).",
            "End-stroke cushioning traps a tiny air pocket near caps to stop loud metal bangs.",
            "Real use: Factory pick-and-place, CNC vises, excavator booms.",
        ],
    },
    {
        "id": "cyl_tandem", "kind": "Cylinder", "name": "Tandem Double-Acting Cylinder",
        "pdf_ref": "UNIT-1 L6", "air_in": "EXTEND: Pressure enters BOTH cap chambers A1 & A2 at once → pushes BOTH pistons together (DOUBLE force!).",
        "air_out": "RETRACT: Pressure enters BOTH rod chambers B1 & B2 → pulls pistons back together.",
        "points": [
            "Two double-acting pistons mounted on ONE common rod inside a longer barrel.",
            "Delivers nearly 2× thrust WITHOUT increasing cylinder diameter!",
            "Ideal when width/space is tight (narrow machine frames).",
            "Real use: High-force compact punching & multi-point clamping fixtures.",
        ],
    },
    {
        "id": "cyl_through", "kind": "Cylinder", "name": "Through-Rod (Double-Rod) Cylinder",
        "pdf_ref": "UNIT-1 L6", "air_in": "EXTEND RIGHT: Air IN Left Port pushes piston RIGHT while Right Port exhausts.",
        "air_out": "EXTEND LEFT: Air IN Right Port pushes piston LEFT — exact EQUAL force & speed both ways!",
        "points": [
            "Piston rod sticks out BOTH ends equally.",
            "Effective area (A_p − A_r) is IDENTICAL on both sides!",
            "Gives identical force AND identical speed in both directions.",
            "Real use: Series hydraulic synchronization & machine-tool table drives.",
        ],
    },
    {
        "id": "cyl_telescopic", "kind": "Cylinder", "name": "Telescopic Multi-Stage Cylinder",
        "pdf_ref": "UNIT-1 L6", "air_in": "EXTEND: Oil enters bottom port → Stage 1 (biggest, strongest) extends first, then Stage 2, then Stage 3!",
        "air_out": "RETRACT: Gravity/return oil pushes smallest stage in first, nesting all tubes back short.",
        "points": [
            "Nested hollow steel sleeves slide out like a pirate telescope.",
            "Huge stroke length packed into a super short retracted height!",
            "Force drops as each smaller sleeve extends (smaller area = faster speed!).",
            "Real use: Dump trucks, hydraulic cranes, garbage compactors.",
        ],
    },
    {
        "id": "cyl_rodless", "kind": "Cylinder", "name": "Rodless Cylinder (Magnetic / Band)",
        "pdf_ref": "UNIT-1 L6", "air_in": "Air enters LEFT port → internal piston slides RIGHT pulling the outer carriage via magnets or sealing band.",
        "air_out": "Air enters RIGHT port → internal piston & carriage slide LEFT.",
        "points": [
            "NO sticking-out rod — entire stroke stays inside the barrel length!",
            "Saves almost 50% machine footprint compared to standard cylinders.",
            "Magnetic coupling version has zero slot leakage (great for cleanrooms!).",
            "Real use: Long CNC doors, packaging conveyors, laser-cutter gantries.",
        ],
    },
    {
        "id": "cyl_impact", "kind": "Cylinder", "name": "Impact Cylinder (High-Speed Punch)",
        "pdf_ref": "UNIT-1 L6", "air_in": "Phase 1: Air charges reservoir behind baffle. Phase 2: Sudden pressure surge dumps through large orifice → HUGE acceleration!",
        "air_out": "Air enters rod end to lift hammer slowly back to top & recharge reservoir.",
        "points": [
            "Stores air in an internal surge chamber above the piston.",
            "Hits speeds of 5–10 m/s (vs. 0.5–1 m/s for normal cylinders)!",
            "Delivers massive kinetic punch force using standard 6 bar shop air.",
            "Real use: Riveting, marking, punching thin sheet metal & embossing.",
        ],
    },
    {
        "id": "cyl_rotary", "kind": "Cylinder", "name": "Rack-and-Pinion Rotary Actuator",
        "pdf_ref": "UNIT-1 L6", "air_in": "Air IN Left port pushes piston + gear rack RIGHT → spins central pinion gear CLOCKWISE.",
        "air_out": "Air IN Right port pushes rack LEFT → spins pinion gear COUNTER-CLOCKWISE.",
        "points": [
            "Converts linear air/oil pressure into crisp rotary torque (90°, 180°, or 360°).",
            "Constant torque output throughout the full rotation angle.",
            "Twin-rack designs double torque and remove side-load on the shaft.",
            "Real use: Opening butterfly valves, flipping parts on assembly belts.",
        ],
    },
    # --- DCVS (ALL FROM UNIT-1 & UNIT-2 PDFs!) ---
    {
        "id": "dcv_3_2_nc", "kind": "DCV", "name": "3/2-Way DCV (Normally Closed, Spring Return)",
        "pdf_ref": "UNIT-1 L5 & UNIT-2 L9", "air_in": "REST (Spring): Port 1 is BLOCKED (no air). Cylinder Port 2 vents out Port 3 → Exhaust!",
        "air_out": "PRESSED: Box slides right → Port 1 connects to Port 2 (air fills cylinder!), Port 3 blocked.",
        "points": [
            "3 ports (1 Supply, 2 Working, 3 Exhaust) & 2 positions.",
            "Standard valve for Single-Acting Cylinders and Pilot pushbuttons!",
            "Normally Closed (NC) means NO air passes until pressed/energized.",
            "Real use: Start pushbuttons, limit switches (a0, a1), SAC control.",
        ],
    },
    {
        "id": "dcv_3_2_no", "kind": "DCV", "name": "3/2-Way DCV (Normally Open)",
        "pdf_ref": "UNIT-2 L9", "air_in": "REST (Spring): Port 1 connects straight to Port 2 (air flows ON automatically!). Port 3 blocked.",
        "air_out": "PRESSED: Port 1 blocks; Port 2 vents out Port 3 → Cylinder retracts / signal turns OFF.",
        "points": [
            "Exact opposite of 3/2 NC — passes air at rest, blocks when actuated.",
            "Used for STOP buttons, safety cut-offs, and pilot air-dump lines.",
            "Real use: Pneumatic emergency stop (press button → immediately vents line!).",
        ],
    },
    {
        "id": "dcv_4_2", "kind": "DCV", "name": "4/2-Way DCV (Bistable Hydraulic Workhorse)",
        "pdf_ref": "UNIT-2 L9", "air_in": "EXTEND (Pilot X/14): P → A fills cap end; B → T drains rod end to tank.",
        "air_out": "RETRACT (Pilot Y/12): P → B fills rod end; A → T drains cap end to tank.",
        "points": [
            "4 ports (P, A, B, T) sharing ONE common return/tank port T.",
            "Classic valve for hydraulic double-acting cylinders.",
            "Note: Shared tank line T means you can't put separate exhaust mufflers/throttles on A and B.",
            "Real use: Hydraulic presses, CNC clamping, agricultural loaders.",
        ],
    },
    {
        "id": "dcv_5_2", "kind": "DCV", "name": "5/2-Way DCV (Double Pilot / Solenoid)",
        "pdf_ref": "UNIT-2 L9 & UNIT-3", "air_in": "EXTEND (Pilot 14): 1 → 4 pushes cylinder OUT while 2 → 3 exhausts!",
        "air_out": "RETRACT (Pilot 12): 1 → 2 pulls cylinder IN while 4 → 5 exhausts!",
        "points": [
            "5 ports (1 Supply, 2 & 4 Working, 3 & 5 Independent Exhausts) & 2 positions.",
            "Independent exhausts let you set DIFFERENT extend vs retract speeds!",
            "Memory Trick: Pilot 14 links 1→4 (extend); Pilot 12 links 1→2 (retract).",
            "Watch out for SIGNAL OVERLAP if 14 and 12 turn on together!",
        ],
    },
    {
        "id": "dcv_5_3", "kind": "DCV", "name": "5/3 & 4/3-Way DCV (3-Position w/ Neutral)",
        "pdf_ref": "UNIT-2 L12", "air_in": "LEFT BOX (14): Extend  |  CENTER (Spring): Holds neutral condition  |  RIGHT BOX (12): Retract.",
        "air_out": "Center Options: Closed (locks load), Open (coasts + unloads pump), Tandem (P→T + locks load!), Float (A,B→T).",
        "points": [
            "3 positions let you STOP a cylinder mid-stroke anywhere!",
            "Springs on both ends automatically snap spool to center when coils turn OFF.",
            "Tandem Center is king in excavators: bucket holds steady while oil idles to tank.",
            "Real use: Excavators, cranes, mid-stroke clamping & safety stops.",
        ],
    },
]


def _arr(p: QPainter, x1, y1, x2, y2, col: QColor, w: float = 2.6) -> None:
    p.setPen(QPen(col, w, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    p.drawLine(QPointF(x1, y1), QPointF(x2, y2))
    ang = math.atan2(y2 - y1, x2 - x1)
    p.setBrush(col); p.setPen(Qt.PenStyle.NoPen)
    p.drawPolygon(QPolygonF([
        QPointF(x2, y2),
        QPointF(x2 - 8 * math.cos(ang - 0.45), y2 - 8 * math.sin(ang - 0.45)),
        QPointF(x2 - 8 * math.cos(ang + 0.45), y2 - 8 * math.sin(ang + 0.45)),
    ]))


class AtlasDiagramWidget(QWidget):
    """Crisp cutaway + airflow arrow diagram for every cylinder & DCV in the PDFs."""

    def __init__(self, entry_id: str) -> None:
        super().__init__()
        self.entry_id = entry_id
        self.setMinimumHeight(185)
        self.setMaximumHeight(200)

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setBrush(QColor("#FFFFFF"))
        p.setPen(QPen(QColor("#CBD5E1"), 1.5))
        p.drawRoundedRect(QRectF(2, 2, self.width() - 4, self.height() - 4), 10, 10)
        sc = min((self.width() - 16) / 640.0, (self.height() - 16) / 170.0)
        p.translate((self.width() - 640 * sc) / 2, (self.height() - 170 * sc) / 2)
        p.scale(sc, sc)

        eid = self.entry_id
        p.setFont(QFont("Lato", 9, QFont.Weight.Bold))

        if eid == "cyl_sac":
            p.setBrush(BLUE_F); p.setPen(QPen(INK, 2.4))
            p.drawRoundedRect(QRectF(120, 48, 220, 68), 6, 6)
            p.fillRect(QRectF(122, 50, 90, 64), RED_F)
            p.setBrush(QColor("#334155")); p.drawRect(QRectF(212, 50, 18, 64)); p.drawRect(QRectF(230, 74, 150, 16))
            # Spring zigzag
            p.setPen(QPen(AMBER_S, 2.6))
            pts = [QPointF(232 + i * 16, 60 if i % 2 == 0 else 104) for i in range(7)]
            p.drawPolyline(QPolygonF(pts))
            _arr(p, 150, 146, 150, 116, RED_S, 3.0)
            p.setPen(RED_S); p.drawText(QRectF(75, 144, 150, 20), Qt.AlignmentFlag.AlignCenter, "Air IN (Port 1)")
            p.setPen(AMBER_S); p.drawText(QRectF(240, 20, 160, 20), Qt.AlignmentFlag.AlignCenter, "Spring returns LEFT")

        elif eid == "cyl_tandem":
            p.setBrush(QColor("#F8FAFC")); p.setPen(QPen(INK, 2.4))
            p.drawRoundedRect(QRectF(70, 50, 390, 66), 6, 6)
            p.fillRect(QRectF(72, 52, 70, 62), RED_F)
            p.fillRect(QRectF(255, 52, 70, 62), RED_F)
            p.setBrush(QColor("#334155"))
            p.drawRect(QRectF(142, 52, 16, 62)); p.drawRect(QRectF(325, 52, 16, 62))
            p.drawRect(QRectF(158, 76, 360, 14))
            p.setPen(QPen(INK, 3)); p.drawLine(QPointF(252, 50), QPointF(252, 116))
            _arr(p, 106, 144, 106, 116, RED_S, 2.8); _arr(p, 290, 144, 290, 116, RED_S, 2.8)
            _arr(p, 526, 83, 590, 83, GREEN_S, 3.5)
            p.setPen(GREEN_S); p.drawText(QRectF(475, 48, 130, 24), Qt.AlignmentFlag.AlignCenter, "2× FORCE!")
            p.setPen(RED_S); p.drawText(QRectF(60, 146, 290, 18), Qt.AlignmentFlag.AlignCenter, "Both Cap Ends A1 + A2 Pressurized Together!")

        elif eid == "cyl_through":
            p.setBrush(BLUE_F); p.setPen(QPen(INK, 2.4))
            p.drawRoundedRect(QRectF(190, 50, 260, 66), 6, 6)
            p.fillRect(QRectF(192, 52, 118, 62), RED_F)
            p.setBrush(QColor("#334155"))
            p.drawRect(QRectF(310, 52, 20, 62)); p.drawRect(QRectF(70, 75, 500, 16))
            _arr(p, 226, 144, 226, 116, RED_S, 2.8); _arr(p, 414, 116, 414, 144, BLUE_S, 2.8)
            p.setPen(INK); p.drawText(QRectF(140, 18, 360, 22), Qt.AlignmentFlag.AlignCenter, "Equal Rod Area Both Ends → EQUAL Speed & Force!")

        elif eid == "cyl_telescopic":
            p.setBrush(BLUE_F); p.setPen(QPen(INK, 2.2))
            p.drawRect(QRectF(80, 52, 180, 68))
            p.setBrush(AMBER_F); p.drawRect(QRectF(260, 62, 150, 48))
            p.setBrush(GREEN_F); p.drawRect(QRectF(410, 72, 130, 28))
            _arr(p, 110, 146, 110, 120, RED_S, 3.0)
            _arr(p, 545, 86, 600, 86, GREEN_S, 3.2)
            p.setPen(INK); p.drawText(QRectF(80, 20, 460, 22), Qt.AlignmentFlag.AlignCenter, "Stage 1 (Strongest)  →  Stage 2  →  Stage 3 (Fastest!)")

        elif eid == "cyl_rodless":
            p.setBrush(BLUE_F); p.setPen(QPen(INK, 2.4))
            p.drawRoundedRect(QRectF(100, 70, 440, 46), 6, 6)
            p.fillRect(QRectF(102, 72, 180, 42), RED_F)
            p.setBrush(QColor("#334155")); p.drawRect(QRectF(282, 72, 34, 42))
            p.setBrush(AMBER_F); p.setPen(QPen(AMBER_S, 2.2))
            p.drawRoundedRect(QRectF(268, 36, 62, 28), 6, 6)
            p.setPen(INK); p.drawText(QRectF(268, 36, 62, 28), Qt.AlignmentFlag.AlignCenter, "CARRIAGE")
            _arr(p, 135, 146, 135, 116, RED_S, 2.8); _arr(p, 505, 116, 505, 146, BLUE_S, 2.8)
            _arr(p, 336, 50, 400, 50, GREEN_S, 3.0)
            p.setPen(INK); p.drawText(QRectF(160, 142, 320, 20), Qt.AlignmentFlag.AlignCenter, "Magnetic / Band Coupling — Zero Rod Stick-Out!")

        elif eid == "cyl_rotary":
            p.setBrush(BLUE_F); p.setPen(QPen(INK, 2.4))
            p.drawRoundedRect(QRectF(90, 96, 460, 44), 6, 6)
            p.setBrush(QColor("#334155")); p.drawRect(QRectF(230, 100, 180, 16))
            p.setBrush(AMBER_F); p.setPen(QPen(AMBER_S, 2.6))
            p.drawEllipse(QPointF(320, 62), 36, 36)
            p.setPen(INK); p.drawText(QRectF(284, 44, 72, 36), Qt.AlignmentFlag.AlignCenter, "PINION\n↻ 180°")
            _arr(p, 120, 160, 120, 140, RED_S, 2.8); _arr(p, 520, 140, 520, 160, BLUE_S, 2.8)
            _arr(p, 160, 118, 224, 118, RED_S, 2.8)

        elif eid == "cyl_impact":
            p.setBrush(AMBER_F); p.setPen(QPen(INK, 2.4))
            p.drawRoundedRect(QRectF(90, 40, 120, 88), 8, 8)
            p.setPen(INK); p.drawText(QRectF(92, 62, 116, 42), Qt.AlignmentFlag.AlignCenter, "Air Surge\nReservoir")
            p.setBrush(BLUE_F); p.drawRoundedRect(QRectF(240, 50, 220, 68), 6, 6)
            p.setBrush(QColor("#334155")); p.drawRect(QRectF(270, 52, 22, 64)); p.drawRect(QRectF(292, 74, 210, 20))
            _arr(p, 210, 84, 240, 84, RED_S, 3.8); _arr(p, 508, 84, 588, 84, RED_S, 3.8)
            p.setPen(RED_S); p.drawText(QRectF(475, 48, 130, 22), Qt.AlignmentFlag.AlignCenter, "5–10 m/s PUNCH!")

        elif eid.startswith("dcv_"):
            boxes = 3 if eid == "dcv_5_3" else 2
            bw, bh = 110, 74
            start_x = 320 - (boxes * bw) / 2
            by = 48
            for i in range(boxes):
                bx = start_x + i * bw
                bg = GREEN_F if i == 0 else (AMBER_F if (boxes == 3 and i == 1) else BLUE_F)
                p.setBrush(bg); p.setPen(QPen(INK, 2.4))
                p.drawRect(QRectF(bx, by, bw, bh))
                if i == 0:
                    _arr(p, bx + 32, by + bh - 8, bx + 32, by + 8, RED_S, 2.6)
                    if eid != "dcv_3_2_no":
                        _arr(p, bx + 76, by + 8, bx + 76, by + bh - 8, BLUE_S, 2.6)
                elif boxes == 3 and i == 1:
                    p.setPen(INK); p.drawText(QRectF(bx, by, bw, bh), Qt.AlignmentFlag.AlignCenter, "NEUTRAL\n(4 options)")
                else:
                    _arr(p, bx + 22, by + bh - 8, bx + 88, by + 8, RED_S, 2.6)
                    _arr(p, bx + 22, by + 8, bx + 88, by + bh - 8, BLUE_S, 2.6)
            p.setPen(RED_S); p.drawText(QRectF(80, 134, 240, 20), Qt.AlignmentFlag.AlignCenter, "Red Arrow = Supply Air/Oil IN")
            p.setPen(BLUE_S); p.drawText(QRectF(320, 134, 240, 20), Qt.AlignmentFlag.AlignCenter, "Blue Arrow = Exhaust / Tank OUT")
            lbls = {
                "dcv_3_2_nc": "3 Ports (1, 2, 3)  •  2 Boxes  •  Blocked at Rest!",
                "dcv_3_2_no": "3 Ports (1, 2, 3)  •  2 Boxes  •  OPEN at Rest!",
                "dcv_4_2": "4 Ports (P, A, B, T)  •  2 Boxes  •  Shared Return T",
                "dcv_5_2": "5 Ports (1,2,3,4,5)  •  2 Boxes  •  Pilots 14 (Ext) / 12 (Ret)",
                "dcv_5_3": "3 Positions: Extend | Neutral (Closed/Open/Tandem/Float) | Retract",
            }
            p.setPen(INK); p.drawText(QRectF(40, 16, 560, 22), Qt.AlignmentFlag.AlignCenter, lbls.get(eid, ""))

        else:  # Default cyl_dac cutaway
            p.setBrush(BLUE_F); p.setPen(QPen(INK, 2.4))
            p.drawRoundedRect(QRectF(120, 48, 280, 68), 6, 6)
            p.fillRect(QRectF(122, 50, 118, 64), RED_F)
            p.setBrush(QColor("#334155")); p.drawRect(QRectF(240, 50, 20, 64)); p.drawRect(QRectF(260, 74, 200, 16))
            _arr(p, 155, 146, 155, 116, RED_S, 3.0); _arr(p, 365, 116, 365, 146, BLUE_S, 3.0)
            _arr(p, 466, 82, 535, 82, GREEN_S, 3.4)
            p.setPen(RED_S); p.drawText(QRectF(80, 146, 150, 18), Qt.AlignmentFlag.AlignCenter, "Air IN (Port 4 / A)")
            p.setPen(BLUE_S); p.drawText(QRectF(290, 146, 150, 18), Qt.AlignmentFlag.AlignCenter, "Exhaust (Port 2 / B)")
