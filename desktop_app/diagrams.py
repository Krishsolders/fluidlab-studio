"""
High-clarity, color-coded, fully labeled textbook-grade vector diagrams
for every FluidLab Studio module (Levels 1-5).

Rendered natively with PyQt6 QPainter — 100% offline, zero watermarks,
razor sharp at any DPI, and designed so beginners understand from scratch!
"""

from __future__ import annotations

import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QBrush, QColor, QFont, QPainter, QPainterPath, QPen, QPolygonF
from PyQt6.QtWidgets import QWidget

from .themes import Theme

# Consistent semantic engineering palette across ALL diagrams
BLUE_FILL = QColor("#BAE6FD")
BLUE_STROKE = QColor("#0284C7")
RED_FILL = QColor("#FECDD3")
RED_STROKE = QColor("#E11D48")
AMBER_FILL = QColor("#FDE68A")
AMBER_STROKE = QColor("#D97706")
GREEN_FILL = QColor("#BBF7D0")
GREEN_STROKE = QColor("#059669")
PURPLE_FILL = QColor("#DDD6FE")
PURPLE_STROKE = QColor("#7C3AED")
SLATE = QColor("#475569")
SLATE_LIGHT = QColor("#E2E8F0")
DARK_INK = QColor("#0F172A")


def _arrow(p: QPainter, x1: float, y1: float, x2: float, y2: float, color: QColor, width: float = 2.6, head: float = 9.0) -> None:
    p.setPen(QPen(color, width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    p.drawLine(QPointF(x1, y1), QPointF(x2, y2))
    ang = math.atan2(y2 - y1, x2 - x1)
    p1 = QPointF(x2 - head * math.cos(ang - 0.45), y2 - head * math.sin(ang - 0.45))
    p2 = QPointF(x2 - head * math.cos(ang + 0.45), y2 - head * math.sin(ang + 0.45))
    p.setBrush(QBrush(color))
    p.setPen(Qt.PenStyle.NoPen)
    p.drawPolygon(QPolygonF([QPointF(x2, y2), p1, p2]))


def _pill(p: QPainter, cx: float, cy: float, text: str, bg: QColor, fg: QColor, border: QColor | None = None, font_size: int = 9) -> None:
    p.setFont(QFont("Ubuntu", font_size, QFont.Weight.Bold))
    fm = p.fontMetrics()
    lines = text.split("\n")
    w = max(fm.horizontalAdvance(ln) for ln in lines) + 18
    h = fm.height() * len(lines) + 10
    rect = QRectF(cx - w / 2, cy - h / 2, w, h)
    p.setBrush(QBrush(bg))
    p.setPen(QPen(border if border else bg.darker(115), 1.4))
    p.drawRoundedRect(rect, 7, 7)
    p.setPen(fg)
    p.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)


def _label(p: QPainter, x: float, y: float, w: float, h: float, text: str, color: QColor = DARK_INK, size: int = 10, bold: bool = True, align=Qt.AlignmentFlag.AlignCenter) -> None:
    p.setFont(QFont("Ubuntu", size, QFont.Weight.Bold if bold else QFont.Weight.Normal))
    p.setPen(color)
    p.drawText(QRectF(x, y, w, h), align, text)


def _callout(p: QPainter, tx: float, ty: float, bx: float, by: float, text: str, color: QColor) -> None:
    p.setPen(QPen(color, 1.5, Qt.PenStyle.DashLine))
    p.drawLine(QPointF(tx, ty), QPointF(bx, by))
    p.setBrush(color)
    p.setPen(Qt.PenStyle.NoPen)
    p.drawEllipse(QPointF(tx, ty), 3.5, 3.5)
    _pill(p, bx, by, text, QColor("#FFFFFF"), color, color, 8)


def _draw_pascal_law(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "PASCAL'S LAW: Same Pressure Everywhere = 10× Force Multiplication!", DARK_INK, 12)

    # U-shaped hydraulic vessel
    p.setBrush(BLUE_FILL)
    p.setPen(QPen(BLUE_STROKE, 3.0))
    path = QPainterPath()
    path.moveTo(140, 110)
    path.lineTo(140, 238)
    path.lineTo(660, 238)
    path.lineTo(660, 95)
    path.lineTo(500, 95)
    path.lineTo(500, 196)
    path.lineTo(220, 196)
    path.lineTo(220, 110)
    path.closeSubpath()
    p.drawPath(path)

    # Small piston (left)
    p.setBrush(QColor("#334155"))
    p.setPen(QPen(DARK_INK, 2))
    p.drawRect(QRectF(142, 98, 76, 18))
    p.drawRect(QRectF(172, 68, 16, 30))
    _arrow(p, 180, 42, 180, 68, RED_STROKE, 3.5, 10)
    _pill(p, 180, 258, "Small Area A₁ = 10 cm²", QColor("#FFFFFF"), BLUE_STROKE, BLUE_STROKE, 9)
    _pill(p, 100, 64, "Push F₁ = 100 N", RED_FILL, RED_STROKE, RED_STROKE, 9)

    # Big piston (right) + Heavy load
    p.setBrush(QColor("#334155"))
    p.setPen(QPen(DARK_INK, 2))
    p.drawRect(QRectF(502, 85, 156, 20))
    p.drawRect(QRectF(568, 58, 24, 27))
    # Car/Load block
    p.setBrush(AMBER_FILL)
    p.setPen(QPen(AMBER_STROKE, 2.2))
    p.drawRoundedRect(QRectF(525, 36, 110, 24), 6, 6)
    _label(p, 525, 36, 110, 24, "LOAD = 1000 N", DARK_INK, 9)
    _arrow(p, 580, 160, 580, 110, GREEN_STROKE, 3.5, 10)
    _arrow(p, 535, 160, 535, 110, GREEN_STROKE, 3.0, 9)
    _arrow(p, 625, 160, 625, 110, GREEN_STROKE, 3.0, 9)
    _pill(p, 580, 258, "Big Area A₂ = 100 cm²  (10× larger!)", GREEN_FILL, GREEN_STROKE, GREEN_STROKE, 9)

    # Equal pressure arrows inside bottom channel
    for px in (255, 325, 395, 465):
        _arrow(p, px - 14, 217, px + 14, 217, BLUE_STROKE, 2.2, 7)
    _pill(p, 360, 166, "P = F₁ / A₁ = 10 bar EVERYWHERE!", QColor("#FFFFFF"), BLUE_STROKE, BLUE_STROKE, 9)
    _label(p, 245, 115, 230, 38, "Trade-off: Push small piston DOWN 10 cm\n→ Big piston lifts UP only 1 cm", SLATE, 9)


def _draw_continuity(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "CONTINUITY & BERNOULLI: Narrow Pipe → Fast Speed & Lower Pressure!", DARK_INK, 12)

    # Stepped pipe
    p.setBrush(BLUE_FILL)
    p.setPen(QPen(BLUE_STROKE, 3.0))
    pipe = QPainterPath()
    pipe.moveTo(80, 95)
    pipe.lineTo(310, 95)
    pipe.lineTo(360, 132)
    pipe.lineTo(540, 132)
    pipe.lineTo(590, 95)
    pipe.lineTo(720, 95)
    pipe.lineTo(720, 205)
    pipe.lineTo(590, 205)
    pipe.lineTo(540, 168)
    pipe.lineTo(360, 168)
    pipe.lineTo(310, 205)
    pipe.lineTo(80, 205)
    pipe.closeSubpath()
    p.drawPath(pipe)

    # Short slow arrows in wide section
    for y in (122, 150, 178):
        _arrow(p, 135, y, 210, y, BLUE_STROKE, 2.5, 8)
    # Long fast arrows in narrow throat
    _arrow(p, 385, 150, 515, 150, RED_STROKE, 3.4, 10)
    # Back to slow
    for y in (122, 150, 178):
        _arrow(p, 625, y, 685, y, BLUE_STROKE, 2.5, 8)

    # Pressure gauges
    for gx, gy, label_t, col, val in [
        (195, 66, "P₁ = HIGH (6.0 bar)", GREEN_STROKE, 0.8),
        (450, 88, "P₂ = LOW (4.2 bar)", RED_STROKE, 0.35),
        (655, 66, "P₃ ≈ 5.6 bar", AMBER_STROKE, 0.7),
    ]:
        p.setPen(QPen(col, 2))
        p.drawLine(QPointF(gx, gy + 18), QPointF(gx, 95 if gx != 450 else 132))
        p.setBrush(QColor("#FFFFFF"))
        p.drawEllipse(QPointF(gx, gy), 18, 18)
        ang = math.pi * (1.2 - val * 0.9)
        p.drawLine(QPointF(gx, gy), QPointF(gx + 12 * math.cos(ang), gy - 12 * math.sin(ang)))
        _pill(p, gx, gy - 26, label_t, QColor("#FFFFFF"), col, col, 8)

    _pill(p, 195, 232, "Wide pipe: Slow v₁", QColor("#FFFFFF"), BLUE_STROKE, BLUE_STROKE, 9)
    _pill(p, 450, 232, "Half diameter → v₂ = 4× faster!", RED_FILL, RED_STROKE, RED_STROKE, 9)
    _pill(p, 400, 265, "Same flow Q = A₁·v₁ = A₂·v₂  (thumb on garden hose!)", AMBER_FILL, DARK_INK, AMBER_STROKE, 9)


def _draw_reynolds_vg(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "FLOW REGIME (REYNOLDS NUMBER) & ISO VG OIL THICKNESS", DARK_INK, 12)

    # Laminar box
    p.setBrush(GREEN_FILL)
    p.setPen(QPen(GREEN_STROKE, 2.2))
    p.drawRoundedRect(QRectF(40, 48, 340, 130), 12, 12)
    _label(p, 40, 54, 340, 22, "LAMINAR FLOW (Re < 2000) — Smooth & Quiet ✅", GREEN_STROKE, 10)
    for y in (92, 114, 136, 158):
        _arrow(p, 70, y, 345, y, GREEN_STROKE, 2.4, 8)

    # Turbulent box
    p.setBrush(RED_FILL)
    p.setPen(QPen(RED_STROKE, 2.2))
    p.drawRoundedRect(QRectF(420, 48, 340, 130), 12, 12)
    _label(p, 420, 54, 340, 22, "TURBULENT FLOW (Re > 4000) — Swirling & Hot 🔥", RED_STROKE, 10)
    for y0, amp in [(96, 8), (124, -10), (150, 9)]:
        path = QPainterPath(QPointF(450, y0))
        for k in range(1, 14):
            xx = 450 + k * 21
            yy = y0 + math.sin(k * 1.1) * amp
            path.lineTo(xx, yy)
        p.setPen(QPen(RED_STROKE, 2.2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawPath(path)

    # ISO VG scale bar
    _label(p, 40, 195, 720, 20, "ISO VG Viscosity Grades @ 40 °C  (IS 9466 / ISO 3448) — Pick Thickness for Climate:", DARK_INK, 10)
    grades = [
        ("VG 22", "Thin\nCold/ROV", QColor("#BAE6FD")),
        ("VG 32", "Light\nCNC Servo", QColor("#A7F3D0")),
        ("VG 46", "Standard\nIndia Default ★", QColor("#FDE68A")),
        ("VG 68", "Thick\nHot Excavator", QColor("#FDBA74")),
        ("VG 100", "Heavy\nMarine Winch", QColor("#FECDD3")),
    ]
    bx = 40
    for title_g, sub_g, col in grades:
        p.setBrush(col)
        p.setPen(QPen(SLATE, 1.5))
        p.drawRoundedRect(QRectF(bx, 220, 136, 48), 8, 8)
        _label(p, bx, 222, 136, 18, title_g, DARK_INK, 10)
        _label(p, bx, 238, 136, 28, sub_g, DARK_INK, 8, False)
        bx += 145


def _draw_frl_cavitation(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "COMPRESSED AIR PREP (F-R-L UNIT)  &  CAVITATION WARNING", DARK_INK, 12)

    stages = [
        (55, "1. Compressor\n& Tank", "Hot wet air\n8–10 bar", AMBER_FILL, AMBER_STROKE),
        (225, "2. F = Filter", "Removes water,\nrust & dust\n(5–40 μm)", BLUE_FILL, BLUE_STROKE),
        (395, "3. R = Regulator", "Holds steady\nworking pressure\n(e.g. 6.0 bar)", GREEN_FILL, GREEN_STROKE),
        (565, "4. L = Lubricator", "Adds optional\nfine oil mist\n(skip in food/lab)", PURPLE_FILL, PURPLE_STROKE),
    ]
    for x, ttl, body, bg, bd in stages:
        p.setBrush(bg)
        p.setPen(QPen(bd, 2.2))
        p.drawRoundedRect(QRectF(x, 52, 135, 92), 12, 12)
        _label(p, x + 4, 58, 127, 30, ttl, DARK_INK, 9)
        _label(p, x + 4, 92, 127, 46, body, SLATE, 8, False)
    for ax in (192, 362, 532):
        _arrow(p, ax, 98, ax + 30, 98, DARK_INK, 2.8, 9)
    _arrow(p, 702, 98, 755, 98, GREEN_STROKE, 3.0, 9)
    _pill(p, 738, 126, "Clean 6 bar!", GREEN_FILL, GREEN_STROKE, GREEN_STROKE, 8)

    # Bottom contrast: Cavitation vs Aeration
    p.setBrush(RED_FILL)
    p.setPen(QPen(RED_STROKE, 2.0))
    p.drawRoundedRect(QRectF(55, 174, 330, 88), 12, 12)
    _label(p, 65, 180, 310, 22, "💥 CAVITATION (Vapor Bubbles Implode)", RED_STROKE, 10, True, Qt.AlignmentFlag.AlignLeft)
    _label(p, 65, 204, 310, 50, "Suction pressure drops BELOW oil vapor pressure.\nBubbles pop violently → pits steel gears & pistons!", DARK_INK, 9, False, Qt.AlignmentFlag.AlignLeft)

    p.setBrush(AMBER_FILL)
    p.setPen(QPen(AMBER_STROKE, 2.0))
    p.drawRoundedRect(QRectF(415, 174, 330, 88), 12, 12)
    _label(p, 425, 180, 310, 22, "🫧 AERATION (Trapped Air Foam)", AMBER_STROKE, 10, True, Qt.AlignmentFlag.AlignLeft)
    _label(p, 425, 204, 310, 50, "Air leaks in through shaft seals or foaming tank.\nMakes cylinder jerky, spongy, & noisy!", DARK_INK, 9, False, Qt.AlignmentFlag.AlignLeft)


def _draw_dcv_5_2(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "HOW TO READ A 5/2-WAY DCV SYMBOL  (Dual Standard Labels!)", DARK_INK, 12)

    # Big clear 2-box valve
    bx, by, box_w, box_h = 260, 86, 140, 100
    # Left pilot box
    p.setBrush(AMBER_FILL)
    p.setPen(QPen(AMBER_STROKE, 2.2))
    p.drawRect(QRectF(bx - 56, by + 22, 56, 56))
    _label(p, bx - 56, by + 24, 56, 52, "14\n(X)", DARK_INK, 10)
    # Right pilot box
    p.setBrush(PURPLE_FILL)
    p.setPen(QPen(PURPLE_STROKE, 2.2))
    p.drawRect(QRectF(bx + 2 * box_w, by + 22, 56, 56))
    _label(p, bx + 2 * box_w, by + 24, 56, 52, "12\n(Y)", DARK_INK, 10)

    # Position 1 (Extend)
    p.setBrush(BLUE_FILL)
    p.setPen(QPen(DARK_INK, 2.8))
    p.drawRect(QRectF(bx, by, box_w, box_h))
    _arrow(p, bx + 42, by + 92, bx + 42, by + 8, GREEN_STROKE, 3.0, 9)
    _arrow(p, bx + 98, by + 8, bx + 98, by + 92, RED_STROKE, 3.0, 9)
    _label(p, bx, by + 106, box_w, 20, "Box 1: EXTEND", GREEN_STROKE, 9)

    # Position 2 (Retract)
    p.setBrush(QColor("#F8FAFC"))
    p.setPen(QPen(DARK_INK, 2.8))
    p.drawRect(QRectF(bx + box_w, by, box_w, box_h))
    _arrow(p, bx + box_w + 28, by + 92, bx + box_w + 108, by + 8, BLUE_STROKE, 2.8, 9)
    _arrow(p, bx + box_w + 28, by + 8, bx + box_w + 108, by + 92, SLATE, 2.8, 9)
    _label(p, bx + box_w, by + 106, box_w, 20, "Box 2: RETRACT", BLUE_STROKE, 9)

    # Port callouts around main valve
    _callout(p, bx - 56, by + 50, 110, 136, "Pilot Extend\n14 (Air) / X (Oil)", AMBER_STROKE)
    _callout(p, bx + 2 * box_w + 56, by + 50, 690, 136, "Pilot Retract\n12 (Air) / Y (Oil)", PURPLE_STROKE)
    _callout(p, bx + 42, by, 210, 56, "Port 4 (A) → Cap End (+)", GREEN_STROKE)
    _callout(p, bx + 98, by, 565, 56, "Port 2 (B) → Rod End (−)", RED_STROKE)
    _callout(p, bx + 70, by + box_h, 400, 232, "Bottom Ports:  5 (T1) Exhaust  |  1 (P) Supply  |  3 (T2) Exhaust", BLUE_STROKE)
    _pill(p, 400, 265, "Rule:  '5/2' means 5 PORTS  and  2 SWITCHING BOXES (positions)!", AMBER_FILL, DARK_INK, AMBER_STROKE, 9)


def _draw_cylinder_cutaway(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "DOUBLE-ACTING CYLINDER CUTAWAY — Why Extension Is Stronger Than Retraction!", DARK_INK, 12)

    # Barrel
    p.setBrush(QColor("#F1F5F9"))
    p.setPen(QPen(DARK_INK, 3.0))
    p.drawRoundedRect(QRectF(120, 92, 370, 110), 8, 8)
    # Cap-end chamber A
    p.fillRect(QRectF(123, 95, 162, 104), BLUE_FILL)
    # Rod-end chamber B
    p.fillRect(QRectF(315, 95, 172, 104), AMBER_FILL)
    # Piston + seals
    p.setBrush(QColor("#334155"))
    p.drawRect(QRectF(285, 95, 30, 104))
    p.setBrush(RED_STROKE)
    p.drawRect(QRectF(290, 92, 6, 8))
    p.drawRect(QRectF(290, 194, 6, 8))
    # Piston rod
    p.setBrush(QColor("#94A3B8"))
    p.setPen(QPen(DARK_INK, 2))
    p.drawRect(QRectF(315, 132, 340, 30))
    _arrow(p, 665, 147, 730, 147, GREEN_STROKE, 3.5, 10)
    _label(p, 620, 102, 145, 28, "Extend Push\nF_ext = P × A_p", GREEN_STROKE, 9)

    # Port arrows
    _arrow(p, 155, 236, 155, 202, BLUE_STROKE, 3.0, 9)
    _arrow(p, 455, 202, 455, 236, AMBER_STROKE, 3.0, 9)
    _pill(p, 155, 254, "Port A (4): Full Cap Area A_p", BLUE_FILL, BLUE_STROKE, BLUE_STROKE, 9)
    _pill(p, 455, 254, "Port B (2): Smaller Ring (A_p − A_r)", AMBER_FILL, AMBER_STROKE, AMBER_STROKE, 9)

    _callout(p, 200, 118, 175, 58, "Chamber A (Push Out)", BLUE_STROKE)
    _callout(p, 300, 94, 355, 58, "Piston + Rubber Seals", RED_STROKE)
    _callout(p, 430, 140, 560, 58, "Steel Rod takes up area!", AMBER_STROKE)


def _draw_logic_valves(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "PNEUMATIC LOGIC GATES: No Electricity Needed!", DARK_INK, 12)

    # Shuttle OR (left)
    p.setBrush(BLUE_FILL)
    p.setPen(QPen(BLUE_STROKE, 2.5))
    p.drawRoundedRect(QRectF(60, 62, 310, 175), 14, 14)
    _label(p, 60, 70, 310, 24, "SHUTTLE VALVE  =  OR Gate", BLUE_STROKE, 11)
    p.setBrush(QColor("#FFFFFF"))
    p.setPen(QPen(DARK_INK, 2))
    p.drawRoundedRect(QRectF(140, 122, 150, 54), 10, 10)
    # Ball sealing right port
    p.setBrush(RED_STROKE)
    p.drawEllipse(QPointF(264, 149), 14, 14)
    _arrow(p, 85, 149, 140, 149, GREEN_STROKE, 3.0, 9)
    _arrow(p, 215, 122, 215, 92, GREEN_STROKE, 3.0, 9)
    _label(p, 80, 186, 270, 38, "Press Button A  OR  Button B → Ball slides\nto block empty side & sends air UP out port 2!", DARK_INK, 9, False)

    # Dual-Pressure AND (right)
    p.setBrush(AMBER_FILL)
    p.setPen(QPen(AMBER_STROKE, 2.5))
    p.drawRoundedRect(QRectF(430, 62, 310, 175), 14, 14)
    _label(p, 430, 70, 310, 24, "DUAL-PRESSURE  =  AND Gate (Safety!)", AMBER_STROKE, 11)
    p.setBrush(QColor("#FFFFFF"))
    p.setPen(QPen(DARK_INK, 2))
    p.drawRoundedRect(QRectF(510, 122, 150, 54), 10, 10)
    p.setBrush(AMBER_STROKE)
    p.drawRect(QRectF(572, 134, 26, 30))
    _arrow(p, 455, 149, 510, 149, GREEN_STROKE, 3.0, 9)
    _arrow(p, 715, 149, 660, 149, GREEN_STROKE, 3.0, 9)
    _arrow(p, 585, 122, 585, 92, GREEN_STROKE, 3.0, 9)
    _label(p, 450, 186, 270, 38, "BOTH Hand A AND Hand B must press!\nKeeps hands safely out of punch presses.", DARK_INK, 9, False)

    _pill(p, 400, 262, "OR = Actuate from 2 stations   •   AND = Two-hand anti-tie-down safety!", GREEN_FILL, GREEN_STROKE, GREEN_STROKE, 9)


def _draw_accumulator(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "BLADDER ACCUMULATOR (Hydraulic Battery)  &  RELIEF VALVE SAFETY", DARK_INK, 12)

    # Steel shell
    p.setBrush(BLUE_FILL)
    p.setPen(QPen(DARK_INK, 3.2))
    p.drawRoundedRect(QRectF(170, 56, 120, 188), 52, 52)
    # N2 bladder inside
    p.setBrush(AMBER_FILL)
    p.setPen(QPen(AMBER_STROKE, 2.5))
    p.drawEllipse(QRectF(190, 74, 80, 92))
    _label(p, 190, 98, 80, 44, "Dry N₂\nGas p₀", DARK_INK, 10)
    _label(p, 178, 190, 104, 30, "Pressurized Oil", BLUE_STROKE, 9)
    _callout(p, 270, 98, 415, 86, "NEVER use Oxygen!\n(Explosion risk!)", RED_STROKE)
    _callout(p, 290, 200, 430, 188, "Stores oil when idle;\nfires fast burst on demand", BLUE_STROKE)

    # Relief valve box on right
    p.setBrush(QColor("#FFFFFF"))
    p.setPen(QPen(RED_STROKE, 2.4))
    p.drawRoundedRect(QRectF(560, 86, 170, 118), 12, 12)
    _label(p, 565, 92, 160, 24, "Safety Relief Valve", RED_STROKE, 10)
    _arrow(p, 600, 176, 685, 118, RED_STROKE, 2.8, 9)
    _label(p, 570, 176, 150, 22, "Cracks open → Tank", SLATE, 8, False)
    _pill(p, 400, 265, "Rule (ISO 4413):  Pre-charge N₂ gas at p₀ = 0.8 to 0.9 × p_min", GREEN_FILL, GREEN_STROKE, GREEN_STROKE, 9)


def _draw_meter_in_out(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "SPEED CONTROL: Why METER-OUT Beats METER-IN in Pneumatics!", DARK_INK, 12)

    for ox, title_m, bg, bd, note, bad in [
        (45, "METER-IN (Pinch Supply IN)", RED_FILL, RED_STROKE, "⚠ Problem: Air entering expands\n→ jerky stick-slip if load drops!", True),
        (415, "METER-OUT (Pinch Exhaust OUT) ★", GREEN_FILL, GREEN_STROKE, "✅ Smooth! Exhaust back-pressure\ncushions piston against jumping!", False),
    ]:
        p.setBrush(bg)
        p.setPen(QPen(bd, 2.2))
        p.drawRoundedRect(QRectF(ox, 48, 340, 210), 14, 14)
        _label(p, ox, 56, 340, 22, title_m, bd, 10)

        # Mini cylinder
        cx = ox + 100
        p.setBrush(QColor("#FFFFFF"))
        p.setPen(QPen(DARK_INK, 2))
        p.drawRect(QRectF(cx, 102, 115, 42))
        p.setBrush(QColor("#334155"))
        p.drawRect(QRectF(cx + 42, 104, 12, 38))
        p.drawRect(QRectF(cx + 54, 118, 95, 10))

        # Throttle icon on IN side (left) vs OUT side (right)
        if bad:
            _pill(p, ox + 75, 178, "THROTTLE", AMBER_FILL, DARK_INK, AMBER_STROKE, 8)
            _arrow(p, ox + 105, 166, ox + 120, 144, RED_STROKE, 2.5, 8)
            _arrow(p, ox + 205, 144, ox + 235, 176, BLUE_STROKE, 2.5, 8)
        else:
            _arrow(p, ox + 115, 176, ox + 120, 144, BLUE_STROKE, 2.5, 8)
            _pill(p, ox + 235, 178, "THROTTLE", AMBER_FILL, DARK_INK, AMBER_STROKE, 8)
            _arrow(p, ox + 205, 144, ox + 215, 166, GREEN_STROKE, 2.5, 8)

        _label(p, ox + 18, 206, 304, 42, note, DARK_INK, 9, True)


def _draw_ladder_latch(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "24V DC DOMINANT-OFF LATCHING LADDER (Simple Student View)", DARK_INK, 12)

    # Vertical power rails
    p.setPen(QPen(RED_STROKE, 4.0))
    p.drawLine(QPointF(90, 48), QPointF(90, 242))
    _pill(p, 90, 38, "+24V", RED_FILL, RED_STROKE, RED_STROKE, 9)

    p.setPen(QPen(BLUE_STROKE, 4.0))
    p.drawLine(QPointF(700, 48), QPointF(700, 242))
    _pill(p, 700, 38, "0V", BLUE_FILL, BLUE_STROKE, BLUE_STROKE, 9)

    # Rung 1 main wire
    p.setPen(QPen(DARK_INK, 2.8))
    p.drawLine(QPointF(90, 96), QPointF(700, 96))
    # Parallel seal-in branch K1 NO
    p.drawLine(QPointF(295, 96), QPointF(295, 162))
    p.drawLine(QPointF(295, 162), QPointF(465, 162))
    p.drawLine(QPointF(465, 162), QPointF(465, 96))

    # Contacts (plain student-friendly names — terminal numbers live in Standards page!)
    _pill(p, 200, 96, "STOP (NC)", RED_FILL, RED_STROKE, RED_STROKE, 9)
    _pill(p, 380, 96, "START (NO)", GREEN_FILL, GREEN_STROKE, GREEN_STROKE, 9)
    _pill(p, 380, 162, "K1 Hold Switch", AMBER_FILL, DARK_INK, AMBER_STROKE, 9)
    _pill(p, 595, 96, "Relay Coil K1", PURPLE_FILL, PURPLE_STROKE, PURPLE_STROKE, 9)

    # Rung 2: K1 drives Solenoid 1M1
    p.setPen(QPen(DARK_INK, 2.6))
    p.drawLine(QPointF(90, 218), QPointF(700, 218))
    _pill(p, 270, 218, "K1 Contact (NO)", AMBER_FILL, DARK_INK, AMBER_STROKE, 9)
    _pill(p, 560, 218, "Solenoid 1M1 (Extends Cyl A!)", BLUE_FILL, BLUE_STROKE, BLUE_STROKE, 9)

    _callout(p, 200, 80, 200, 52, "OUTSIDE loop → STOP always wins!", RED_STROKE)
    _label(p, 95, 246, 610, 24, "Tap START → K1 turns ON → K1 holds itself ON → Tap STOP → drops OFF immediately!", SLATE, 9, True)


def _draw_cascade_plc(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "A+ B+ | B− A−  CASCADE SPLIT  &  PLC SCAN CYCLE", DARK_INK, 12)

    # Top: Cascade sequence chart
    p.setBrush(BLUE_FILL)
    p.setPen(QPen(BLUE_STROKE, 2.2))
    p.drawRoundedRect(QRectF(45, 50, 320, 82), 12, 12)
    _label(p, 55, 56, 300, 22, "GROUP 1  (Supply Line G1 ON)", BLUE_STROKE, 10)
    _pill(p, 130, 102, "1. A+  (Clamp)", QColor("#FFFFFF"), BLUE_STROKE, BLUE_STROKE, 9)
    _arrow(p, 190, 102, 225, 102, DARK_INK, 2.4, 8)
    _pill(p, 290, 102, "2. B+  (Stamp)", QColor("#FFFFFF"), BLUE_STROKE, BLUE_STROKE, 9)

    # Split wall
    p.setPen(QPen(RED_STROKE, 3.0, Qt.PenStyle.DashLine))
    p.drawLine(QPointF(400, 46), QPointF(400, 140))
    _pill(p, 400, 44, "SPLIT!", RED_FILL, RED_STROKE, RED_STROKE, 8)

    p.setBrush(AMBER_FILL)
    p.setPen(QPen(AMBER_STROKE, 2.2))
    p.drawRoundedRect(QRectF(435, 50, 320, 82), 12, 12)
    _label(p, 445, 56, 300, 22, "GROUP 2  (Supply Line G2 ON)", AMBER_STROKE, 10)
    _pill(p, 520, 102, "3. B−  (Retract)", QColor("#FFFFFF"), AMBER_STROKE, AMBER_STROKE, 9)
    _arrow(p, 582, 102, 616, 102, DARK_INK, 2.4, 8)
    _pill(p, 680, 102, "4. A−  (Release)", QColor("#FFFFFF"), AMBER_STROKE, AMBER_STROKE, 9)

    # Bottom: PLC Scan Cycle Ring
    _label(p, 45, 148, 710, 22, "IEC 61131-3 PLC Scan Cycle (repeats every ~2–10 ms!):", DARK_INK, 10)
    steps = [
        (55, "1. READ INPUTS\n(DI: buttons, a0/a1)", GREEN_FILL, GREEN_STROKE),
        (240, "2. RUN PROGRAM\n(Ladder / TON / CTU)", BLUE_FILL, BLUE_STROKE),
        (425, "3. WRITE OUTPUTS\n(DO: solenoids 1M1)", AMBER_FILL, AMBER_STROKE),
        (610, "4. DIAGNOSTICS\n(& Comm Housekeep)", PURPLE_FILL, PURPLE_STROKE),
    ]
    for sx, stxt, bg, bd in steps:
        p.setBrush(bg)
        p.setPen(QPen(bd, 2.2))
        p.drawRoundedRect(QRectF(sx, 178, 145, 62), 10, 10)
        _label(p, sx + 4, 182, 137, 54, stxt, DARK_INK, 9)
    for ax in (202, 387, 572):
        _arrow(p, ax, 209, ax + 35, 209, DARK_INK, 2.5, 8)
    _label(p, 55, 246, 700, 20, "↺  Then immediately loops back to Step 1!  (Decoupled via VirtualIOBus in FluidLab Studio)", SLATE, 9, True)


def _draw_sync_regen(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "REGENERATIVE FAST-EXTEND LOOP  &  DUAL-CYLINDER SYNCHRONIZATION", DARK_INK, 12)
    p.setBrush(BLUE_FILL)
    p.setPen(QPen(BLUE_STROKE, 2.2))
    p.drawRoundedRect(QRectF(45, 52, 335, 195), 14, 14)
    _label(p, 50, 58, 325, 22, "Regenerative (Fast Approach)", BLUE_STROKE, 10)
    p.setBrush(QColor("#FFFFFF"))
    p.setPen(QPen(DARK_INK, 2))
    p.drawRect(QRectF(100, 104, 180, 48))
    p.setBrush(QColor("#334155"))
    p.drawRect(QRectF(175, 106, 18, 44))
    p.drawRect(QRectF(193, 120, 130, 16))
    # Feedback loop rod -> cap
    p.setPen(QPen(RED_STROKE, 2.6))
    p.drawLine(QPointF(255, 152), QPointF(255, 192))
    p.drawLine(QPointF(255, 192), QPointF(125, 192))
    _arrow(p, 125, 192, 125, 152, RED_STROKE, 2.6, 8)
    _label(p, 55, 202, 315, 38, "Rod oil loops BACK into cap end!\nSpeed = Q / A_rod (faster!) • Force = P × A_rod", DARK_INK, 8, True)

    p.setBrush(GREEN_FILL)
    p.setPen(QPen(GREEN_STROKE, 2.2))
    p.drawRoundedRect(QRectF(420, 52, 335, 195), 14, 14)
    _label(p, 425, 58, 325, 22, "Why Parallel Cylinders Drift", GREEN_STROKE, 10)
    _pill(p, 505, 118, "Cyl 1 (Light 50 kg)", QColor("#FFFFFF"), GREEN_STROKE, GREEN_STROKE, 9)
    _pill(p, 665, 118, "Cyl 2 (Heavy 200 kg)", RED_FILL, RED_STROKE, RED_STROKE, 9)
    _arrow(p, 505, 138, 505, 188, GREEN_STROKE, 3.0, 9)
    _arrow(p, 665, 138, 665, 160, RED_STROKE, 2.5, 8)
    _label(p, 435, 196, 305, 42, "Fluid is lazy! Moves lighter side FIRST.\nFix: flow divider, series matched area, or servo!", DARK_INK, 8, True)


def _draw_telescopic_diag(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "TELESCOPIC MULTI-STAGE CYLINDER — Huge Stroke, Tiny Folded Height!", DARK_INK, 12)
    # Stage 1 (outermost, biggest)
    p.setBrush(BLUE_FILL); p.setPen(QPen(DARK_INK, 2.6))
    p.drawRoundedRect(QRectF(70, 74, 210, 122), 6, 6)
    _label(p, 72, 118, 206, 36, "Stage 1 (Biggest)\nMoves 1st — Strongest!", DARK_INK, 9)
    # Stage 2 (middle)
    p.setBrush(AMBER_FILL); p.setPen(QPen(DARK_INK, 2.4))
    p.drawRect(QRectF(280, 92, 185, 86))
    _label(p, 282, 118, 181, 36, "Stage 2 (Mid)\nMoves 2nd", DARK_INK, 9)
    # Stage 3 (innermost, smallest, fastest)
    p.setBrush(GREEN_FILL); p.setPen(QPen(DARK_INK, 2.2))
    p.drawRect(QRectF(465, 110, 170, 50))
    _label(p, 467, 118, 166, 34, "Stage 3 (Smallest)\nMoves 3rd — Fastest!", DARK_INK, 8)
    # Pressure supply arrow at base
    _arrow(p, 115, 232, 115, 198, RED_STROKE, 3.4, 10)
    _pill(p, 120, 246, "Fluid IN (Base Port)", RED_FILL, RED_STROKE, RED_STROKE, 8)
    # Push out arrow
    _arrow(p, 642, 135, 726, 135, GREEN_STROKE, 3.8, 11)
    _pill(p, 686, 98, "LOAD LIFT!", GREEN_FILL, GREEN_STROKE, GREEN_STROKE, 8)
    # Retract note
    _pill(p, 420, 246, "As area shrinks: Force ↓  |  Speed ↑  |  Folds down to ~35% length!", AMBER_FILL, DARK_INK, AMBER_STROKE, 9)
    _callout(p, 280, 74, 300, 48, "Nested Hollow Sleeves", BLUE_STROKE)


def _draw_tandem_diag(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "TANDEM DOUBLE-ACTING CYLINDER — 2× Force, Same Bore Width!", DARK_INK, 12)
    p.setBrush(QColor("#F8FAFC")); p.setPen(QPen(DARK_INK, 2.6))
    p.drawRoundedRect(QRectF(80, 86, 470, 96), 8, 8)
    p.fillRect(QRectF(83, 89, 88, 90), RED_FILL)
    p.fillRect(QRectF(315, 89, 88, 90), RED_FILL)
    p.setBrush(QColor("#334155"))
    p.drawRect(QRectF(171, 89, 20, 90)); p.drawRect(QRectF(403, 89, 20, 90))
    p.drawRect(QRectF(191, 124, 420, 20))
    p.setPen(QPen(DARK_INK, 3.2)); p.drawLine(QPointF(312, 86), QPointF(312, 182))
    _arrow(p, 125, 224, 125, 184, RED_STROKE, 3.0, 9)
    _arrow(p, 358, 224, 358, 184, RED_STROKE, 3.0, 9)
    _arrow(p, 616, 134, 710, 134, GREEN_STROKE, 3.8, 10)
    _pill(p, 240, 246, "Cap Chambers A1 & A2 BOTH Pressurized Together!", RED_FILL, RED_STROKE, RED_STROKE, 9)
    _pill(p, 650, 96, "~2× THRUST!", GREEN_FILL, GREEN_STROKE, GREEN_STROKE, 9)


def _draw_through_rod_diag(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "THROUGH-ROD (DOUBLE-ROD) CYLINDER — Equal Force & Speed Both Ways!", DARK_INK, 12)
    p.setBrush(BLUE_FILL); p.setPen(QPen(DARK_INK, 2.6))
    p.drawRoundedRect(QRectF(230, 86, 340, 96), 8, 8)
    p.fillRect(QRectF(233, 89, 152, 90), RED_FILL)
    p.setBrush(QColor("#334155"))
    p.drawRect(QRectF(385, 89, 24, 90))
    p.drawRect(QRectF(80, 122, 640, 24))
    _arrow(p, 280, 224, 280, 184, RED_STROKE, 3.0, 9)
    _arrow(p, 520, 184, 520, 224, BLUE_STROKE, 3.0, 9)
    _pill(p, 400, 250, "Same rod area on left AND right → EQUAL force & speed both directions!", GREEN_FILL, GREEN_STROKE, GREEN_STROKE, 9)


def _draw_rodless_diag(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "RODLESS CYLINDER (Magnetic / Sealing Band) — Zero Rod Stick-Out!", DARK_INK, 12)
    p.setBrush(BLUE_FILL); p.setPen(QPen(DARK_INK, 2.6))
    p.drawRoundedRect(QRectF(100, 118, 600, 68), 8, 8)
    p.fillRect(QRectF(103, 121, 230, 62), RED_FILL)
    p.setBrush(QColor("#334155")); p.drawRect(QRectF(333, 121, 46, 62))
    p.setBrush(AMBER_FILL); p.setPen(QPen(AMBER_STROKE, 2.4))
    p.drawRoundedRect(QRectF(314, 68, 84, 42), 8, 8)
    _label(p, 314, 68, 84, 42, "CARRIAGE", DARK_INK, 9)
    _arrow(p, 150, 224, 150, 188, RED_STROKE, 3.0, 9)
    _arrow(p, 650, 188, 650, 224, BLUE_STROKE, 3.0, 9)
    _arrow(p, 406, 89, 505, 89, GREEN_STROKE, 3.4, 10)
    _pill(p, 400, 248, "Saves ~50% machine length — ideal for sliding doors, gantries & packaging!", PURPLE_FILL, PURPLE_STROKE, PURPLE_STROKE, 9)


def _draw_impact_diag(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "IMPACT CYLINDER — Built-In Surge Tank for 5–10 m/s Punch Speed!", DARK_INK, 12)
    p.setBrush(AMBER_FILL); p.setPen(QPen(DARK_INK, 2.6))
    p.drawRoundedRect(QRectF(90, 74, 165, 126), 10, 10)
    _label(p, 92, 114, 161, 46, "Upper Air\nSurge Reservoir", DARK_INK, 10)
    p.setBrush(BLUE_FILL); p.setPen(QPen(DARK_INK, 2.6))
    p.drawRoundedRect(QRectF(285, 86, 260, 102), 8, 8)
    p.setBrush(QColor("#334155"))
    p.drawRect(QRectF(320, 89, 26, 96)); p.drawRect(QRectF(346, 124, 250, 26))
    _arrow(p, 255, 137, 290, 137, RED_STROKE, 4.5, 11)
    _arrow(p, 604, 137, 710, 137, RED_STROKE, 4.5, 12)
    _pill(p, 660, 96, "5–10 m/s!", RED_FILL, RED_STROKE, RED_STROKE, 9)
    _pill(p, 400, 246, "Sudden dump of trapped air accelerates piston ~10× faster than normal cylinders!", AMBER_FILL, DARK_INK, AMBER_STROKE, 9)


def _draw_rotary_diag(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "RACK-AND-PINION ROTARY ACTUATOR — Linear Air → Rotary Torque!", DARK_INK, 12)
    p.setBrush(BLUE_FILL); p.setPen(QPen(DARK_INK, 2.6))
    p.drawRoundedRect(QRectF(120, 146, 560, 62), 8, 8)
    p.setBrush(QColor("#334155")); p.drawRect(QRectF(280, 150, 240, 20))
    p.setBrush(AMBER_FILL); p.setPen(QPen(AMBER_STROKE, 2.8))
    p.drawEllipse(QPointF(400, 102), 46, 46)
    _label(p, 354, 80, 92, 44, "PINION\n↻ 90°/180°", DARK_INK, 9)
    _arrow(p, 165, 240, 165, 210, RED_STROKE, 3.0, 9)
    _arrow(p, 635, 210, 635, 240, BLUE_STROKE, 3.0, 9)
    _arrow(p, 200, 177, 270, 177, RED_STROKE, 3.0, 9)
    _pill(p, 400, 250, "Constant torque across full angle — great for valves & part-flipping!", GREEN_FILL, GREEN_STROKE, GREEN_STROKE, 9)


def _draw_sac_diag(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "SINGLE-ACTING CYLINDER (SAC) — One-Way Power + Spring Return!", DARK_INK, 12)
    p.setBrush(BLUE_FILL); p.setPen(QPen(DARK_INK, 2.6))
    p.drawRoundedRect(QRectF(160, 86, 320, 96), 8, 8)
    p.fillRect(QRectF(163, 89, 130, 90), RED_FILL)
    p.setBrush(QColor("#334155")); p.drawRect(QRectF(293, 89, 24, 90)); p.drawRect(QRectF(317, 122, 240, 24))
    p.setPen(QPen(AMBER_STROKE, 3.0))
    p.drawPolyline(QPolygonF([QPointF(320 + i * 24, 98 if i % 2 == 0 else 170) for i in range(7)]))
    _arrow(p, 210, 226, 210, 184, RED_STROKE, 3.2, 10)
    _pill(p, 210, 248, "Air IN (Port 1)", RED_FILL, RED_STROKE, RED_STROKE, 9)
    _pill(p, 480, 248, "Spring pushes LEFT when vented (~50% less air!)", AMBER_FILL, DARK_INK, AMBER_STROKE, 9)


def _draw_pump_families(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "POSITIVE-DISPLACEMENT HYDRAULIC PUMP FAMILIES (Compare Cutaways!)", DARK_INK, 12)
    # 1. External Gear Pump
    p.setBrush(BLUE_FILL); p.setPen(QPen(BLUE_STROKE, 2.2))
    p.drawRoundedRect(QRectF(36, 48, 224, 190), 12, 12)
    _label(p, 40, 54, 216, 20, "1. External Gear Pump", BLUE_STROKE, 10)
    p.setBrush(QColor("#FFFFFF")); p.setPen(QPen(DARK_INK, 2))
    p.drawEllipse(QPointF(122, 134), 34, 34)
    p.drawEllipse(QPointF(176, 134), 34, 34)
    p.setBrush(AMBER_FILL)
    p.drawEllipse(QPointF(122, 134), 12, 12)
    p.drawEllipse(QPointF(176, 134), 12, 12)
    _arrow(p, 149, 196, 149, 170, GREEN_STROKE, 2.8, 8)
    _arrow(p, 149, 98, 149, 76, RED_STROKE, 2.8, 8)
    _label(p, 42, 196, 212, 36, "Tough, low cost • Up to 250 bar\nOil carried around OUTER tooth edge", DARK_INK, 8, False)

    # 2. Balanced Vane Pump
    p.setBrush(GREEN_FILL); p.setPen(QPen(GREEN_STROKE, 2.2))
    p.drawRoundedRect(QRectF(288, 48, 224, 190), 12, 12)
    _label(p, 292, 54, 216, 20, "2. Balanced Vane Pump", GREEN_STROKE, 10)
    p.setBrush(QColor("#FFFFFF")); p.setPen(QPen(DARK_INK, 2))
    p.drawEllipse(QRectF(342, 92, 116, 86))
    p.setBrush(AMBER_FILL)
    p.drawEllipse(QPointF(400, 135), 26, 26)
    for ang_deg in range(0, 360, 45):
        a = math.radians(ang_deg)
        p.setPen(QPen(DARK_INK, 2))
        p.drawLine(QPointF(400 + 24 * math.cos(a), 135 + 24 * math.sin(a)), QPointF(400 + 48 * math.cos(a), 135 + 39 * math.sin(a)))
    _label(p, 294, 196, 212, 36, "Quiet, low ripple • Up to 175 bar\nSliding vanes seal cam ring!", DARK_INK, 8, False)

    # 3. Axial Piston Pump
    p.setBrush(PURPLE_FILL); p.setPen(QPen(PURPLE_STROKE, 2.2))
    p.drawRoundedRect(QRectF(540, 48, 224, 190), 12, 12)
    _label(p, 544, 54, 216, 20, "3. Axial Piston (Swash-Plate)", PURPLE_STROKE, 10)
    p.setBrush(QColor("#334155")); p.setPen(QPen(DARK_INK, 2))
    p.drawPolygon(QPolygonF([QPointF(580, 96), QPointF(602, 86), QPointF(628, 174), QPointF(606, 184)]))
    p.setBrush(QColor("#FFFFFF")); p.setPen(QPen(DARK_INK, 2))
    p.drawRect(QRectF(636, 98, 92, 72))
    p.setBrush(RED_FILL)
    p.drawRect(QRectF(606, 108, 60, 12))
    p.drawRect(QRectF(622, 148, 44, 12))
    _label(p, 546, 196, 212, 36, "Efficiency > 90% • Up to 420 bar!\nTilt swash-plate → variable flow Q", DARK_INK, 8, False)
    _pill(p, 400, 258, "Remember: Positive-Displacement pumps make FLOW — Load resistance creates PRESSURE!", AMBER_FILL, DARK_INK, AMBER_STROKE, 9)


def _draw_neutral_centers(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "ALL 4 NEUTRAL CENTER POSITIONS (4/3 & 5/3 DCVs) — Memorize This!", DARK_INK, 12)
    centers = [
        (36, "CLOSED CENTER", "All ports blocked!\nHolds load rigidly;\nneeds relief/unload.", BLUE_FILL, BLUE_STROKE, "closed"),
        (222, "OPEN CENTER", "P, A, B, T ALL linked!\nUnloads pump; load\ncoasts freely.", GREEN_FILL, GREEN_STROKE, "open"),
        (408, "TANDEM CENTER ★", "P→T (unloads pump!)\nA & B blocked (holds\nload steady!).", AMBER_FILL, AMBER_STROKE, "tandem"),
        (594, "FLOAT CENTER", "P blocked; A & B → T!\nExternal force moves\ncylinder easily.", PURPLE_FILL, PURPLE_STROKE, "float"),
    ]
    for x, ttl, desc, bg, bd, kind in centers:
        p.setBrush(bg); p.setPen(QPen(bd, 2.2))
        p.drawRoundedRect(QRectF(x, 48, 170, 200), 12, 12)
        _label(p, x + 4, 54, 162, 22, ttl, bd, 9)
        bx, by, bw, bh = x + 38, 86, 94, 72
        p.setBrush(QColor("#FFFFFF")); p.setPen(QPen(DARK_INK, 2.2))
        p.drawRect(QRectF(bx, by, bw, bh))
        ax1, ax2 = bx + 26, bx + 68
        p.setPen(QPen(DARK_INK, 2.4))
        if kind == "closed":
            for px in (ax1, ax2):
                p.drawLine(QPointF(px, by), QPointF(px, by + 16)); p.drawLine(QPointF(px - 8, by + 16), QPointF(px + 8, by + 16))
                p.drawLine(QPointF(px, by + bh), QPointF(px, by + bh - 16)); p.drawLine(QPointF(px - 8, by + bh - 16), QPointF(px + 8, by + bh - 16))
        elif kind == "open":
            p.drawLine(QPointF(ax1, by), QPointF(ax1, by + bh)); p.drawLine(QPointF(ax2, by), QPointF(ax2, by + bh))
            p.drawLine(QPointF(ax1, by + bh / 2), QPointF(ax2, by + bh / 2))
        elif kind == "tandem":
            for px in (ax1, ax2):
                p.drawLine(QPointF(px, by), QPointF(px, by + 16)); p.drawLine(QPointF(px - 8, by + 16), QPointF(px + 8, by + 16))
            p.drawLine(QPointF(ax1, by + bh), QPointF(ax1, by + bh - 22))
            p.drawLine(QPointF(ax1, by + bh - 22), QPointF(ax2, by + bh - 22))
            p.drawLine(QPointF(ax2, by + bh - 22), QPointF(ax2, by + bh))
        elif kind == "float":
            p.drawLine(QPointF(ax1, by + bh), QPointF(ax1, by + bh - 16)); p.drawLine(QPointF(ax1 - 8, by + bh - 16), QPointF(ax1 + 8, by + bh - 16))
            p.drawLine(QPointF(ax1, by), QPointF(ax1, by + 26))
            p.drawLine(QPointF(ax2, by), QPointF(ax2, by + bh))
            p.drawLine(QPointF(ax1, by + 26), QPointF(ax2, by + 26))
        _label(p, bx + 16, by - 14, 20, 14, "A", DARK_INK, 8); _label(p, bx + 58, by - 14, 20, 14, "B", DARK_INK, 8)
        _label(p, bx + 16, by + bh + 1, 20, 14, "P", DARK_INK, 8); _label(p, bx + 58, by + bh + 1, 20, 14, "T", DARK_INK, 8)
        _label(p, x + 8, 178, 154, 62, desc, DARK_INK, 8, False)
    _pill(p, 400, 265, "Excavators use TANDEM center — bucket holds steady while engine idles lightly!", GREEN_FILL, GREEN_STROKE, GREEN_STROKE, 9)


def _draw_check_qev(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "CHECK, PILOT-OPERATED CHECK (POC) & QUICK EXHAUST VALVES", DARK_INK, 12)
    boxes = [
        (36, "1. Check Valve", "Free flow →\nBlocks reverse ←\nCracks at 0.2–5 bar", BLUE_FILL, BLUE_STROKE),
        (288, "2. Pilot Check (POC)", "Add pilot port X!\nUnlocks reverse flow\nfor vertical holding!", AMBER_FILL, AMBER_STROKE),
        (540, "3. Quick Exhaust (QEV)", "Mounted AT cylinder!\nDumps exhaust port 3\n→ 2× faster return!", GREEN_FILL, GREEN_STROKE),
    ]
    for idx, (x, ttl, body, bg, bd) in enumerate(boxes):
        p.setBrush(bg); p.setPen(QPen(bd, 2.2))
        p.drawRoundedRect(QRectF(x, 50, 224, 195), 12, 12)
        _label(p, x + 4, 56, 216, 22, ttl, bd, 10)
        p.setBrush(QColor("#FFFFFF")); p.setPen(QPen(DARK_INK, 2))
        p.drawRoundedRect(QRectF(x + 42, 96, 140, 62), 8, 8)
        p.setBrush(RED_STROKE if idx != 2 else GREEN_STROKE)
        p.drawEllipse(QPointF(x + 112, 127), 12, 12)
        if idx == 0:
            _arrow(p, x + 16, 127, x + 64, 127, GREEN_STROKE, 2.8, 8)
            _arrow(p, x + 162, 127, x + 208, 127, GREEN_STROKE, 2.8, 8)
        elif idx == 1:
            _arrow(p, x + 112, 182, x + 112, 158, AMBER_STROKE, 2.8, 8)
            _pill(p, x + 112, 174, "X pilot", AMBER_FILL, DARK_INK, AMBER_STROKE, 7)
        else:
            _arrow(p, x + 112, 158, x + 112, 186, RED_STROKE, 3.0, 9)
            _pill(p, x + 112, 174, "Port 3 → Muffler!", RED_FILL, RED_STROKE, RED_STROKE, 7)
        _label(p, x + 10, 186, 204, 52, body, DARK_INK, 8, False)
    _pill(p, 400, 265, "Always add a silencer/muffler on QEV exhaust port 3 (< 85 dBA safety!)", AMBER_FILL, DARK_INK, AMBER_STROKE, 9)


def _draw_pressure_valves(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "4 PRESSURE CONTROL VALVES — Know The Exact Difference!", DARK_INK, 12)
    items = [
        (36, "RELIEF\n(Safety)", "NC • Internal Drain\nDumps excess P → T\nProtects the PUMP!", RED_FILL, RED_STROKE),
        (222, "REDUCING\n(Lower Branch)", "NO • External Drain L\nKeeps branch at lower\nsteady pressure!", BLUE_FILL, BLUE_STROKE),
        (408, "SEQUENCE\n(Order A → B)", "NC • External Drain L\nOpens to Cyl B AFTER\nCyl A clamps tight!", AMBER_FILL, AMBER_STROKE),
        (594, "COUNTERBALANCE\n(Hold Vertical)", "NC • Prevents drop\nHolds gravity load\nagainst hose burst!", GREEN_FILL, GREEN_STROKE),
    ]
    for x, ttl, body, bg, bd in items:
        p.setBrush(bg); p.setPen(QPen(bd, 2.2))
        p.drawRoundedRect(QRectF(x, 52, 170, 192), 12, 12)
        _label(p, x + 4, 58, 162, 36, ttl, bd, 9)
        p.setBrush(QColor("#FFFFFF")); p.setPen(QPen(DARK_INK, 2))
        p.drawRect(QRectF(x + 48, 102, 74, 58))
        _arrow(p, x + 66, 152, x + 104, 110, bd, 2.6, 8)
        _label(p, x + 8, 168, 154, 68, body, DARK_INK, 8, False)
    _pill(p, 400, 265, "Exam Gold:  Relief = Internal Drain   |   Reducing & Sequence = External Drain (L / Y)!", PURPLE_FILL, PURPLE_STROKE, PURPLE_STROKE, 9)


def _draw_direct_indirect(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "DIRECT vs. INDIRECT PILOT ACTUATION", DARK_INK, 12)
    # Direct
    p.setBrush(AMBER_FILL); p.setPen(QPen(AMBER_STROKE, 2.2))
    p.drawRoundedRect(QRectF(40, 50, 340, 195), 12, 12)
    _label(p, 45, 58, 330, 22, "DIRECT (Small Cyl ≤ 32 mm)", AMBER_STROKE, 10)
    _pill(p, 110, 140, "Pushbutton\n3/2 Valve", QColor("#FFFFFF"), DARK_INK, DARK_INK, 9)
    _arrow(p, 165, 140, 245, 140, RED_STROKE, 4.0, 10)
    _pill(p, 300, 140, "Cylinder\n1A1", BLUE_FILL, BLUE_STROKE, BLUE_STROKE, 9)
    _label(p, 55, 186, 310, 48, "Full heavy cylinder air runs through button!\nSimple & cheap — slow on long hoses.", DARK_INK, 8, False)

    # Indirect
    p.setBrush(GREEN_FILL); p.setPen(QPen(GREEN_STROKE, 2.2))
    p.drawRoundedRect(QRectF(420, 50, 340, 195), 12, 12)
    _label(p, 425, 58, 330, 22, "INDIRECT PILOT (Big Cyl > 32 mm) ★", GREEN_STROKE, 10)
    _pill(p, 485, 140, "Tiny Pilot\nButton", QColor("#FFFFFF"), DARK_INK, DARK_INK, 8)
    _arrow(p, 535, 140, 585, 140, AMBER_STROKE, 2.0, 7)
    _pill(p, 628, 140, "Main 5/2\nDCV", PURPLE_FILL, PURPLE_STROKE, PURPLE_STROKE, 8)
    _arrow(p, 672, 140, 706, 140, RED_STROKE, 4.2, 10)
    _pill(p, 730, 140, "Big\nCyl", BLUE_FILL, BLUE_STROKE, BLUE_STROKE, 8)
    _label(p, 435, 186, 310, 48, "Thin 4 mm pilot signal shifts huge valve\nmounted right next to the cylinder = snappy!", DARK_INK, 8, False)
    _pill(p, 400, 265, "Think of indirect control like a light-switch pilot controlling a big factory relay!", BLUE_FILL, BLUE_STROKE, BLUE_STROKE, 9)


def _draw_sensors_switches(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "COMMON SWITCHES & CYLINDER SENSORS (How They Work!)", DARK_INK, 12)
    cards = [
        (40, "Relay Coil\n(Power In)", "Electromagnet!\nPulls switches ON", PURPLE_FILL, PURPLE_STROKE),
        (225, "NO Switch\n(Normally Open)", "OPEN at rest\nCloses when pressed", GREEN_FILL, GREEN_STROKE),
        (410, "NC Switch\n(Normally Closed)", "CLOSED at rest\nOpens when pressed", RED_FILL, RED_STROKE),
        (595, "Magnetic Reed\nSensor (T-Slot)", "Senses piston magnet\n— ZERO wear!", BLUE_FILL, BLUE_STROKE),
    ]
    for x, ttl, body, bg, bd in cards:
        p.setBrush(bg); p.setPen(QPen(bd, 2.2))
        p.drawRoundedRect(QRectF(x, 60, 165, 165), 12, 12)
        _label(p, x + 8, 76, 149, 44, ttl, bd, 10)
        p.setBrush(QColor("#FFFFFF")); p.setPen(QPen(DARK_INK, 1.5))
        p.drawRoundedRect(QRectF(x + 18, 134, 129, 72), 8, 8)
        _label(p, x + 22, 144, 121, 52, body, DARK_INK, 9, False)
    _pill(p, 400, 252, "Need exact IEC terminal codes (11–12 / 13–14 / A1–A2)? Open the Standards tab!", AMBER_FILL, DARK_INK, AMBER_STROKE, 9)


def _draw_solenoids_timers(p: QPainter, w: float, h: float) -> None:
    _label(p, 0, 8, w, 24, "SINGLE vs. DOUBLE SOLENOID  &  TON / TOF TIMING WAVEFORMS", DARK_INK, 12)
    # Single vs Double
    p.setBrush(AMBER_FILL); p.setPen(QPen(AMBER_STROKE, 2.2))
    p.drawRoundedRect(QRectF(36, 48, 344, 98), 12, 12)
    _label(p, 44, 54, 328, 22, "Single-Solenoid (Spring Return SR)", AMBER_STROKE, 10)
    _label(p, 48, 80, 320, 58, "Power cut → spring snaps spool HOME!\nFail-safe release, needs K1 electrical latch.", DARK_INK, 9, False)

    p.setBrush(BLUE_FILL); p.setPen(QPen(BLUE_STROKE, 2.2))
    p.drawRoundedRect(QRectF(420, 48, 344, 98), 12, 12)
    _label(p, 428, 54, 328, 22, "Double-Solenoid (Bistable Memory)", BLUE_STROKE, 10)
    _label(p, 432, 80, 320, 58, "Power cut → HOLDS last position!\nOnly needs a brief pulse (beware overlap!).", DARK_INK, 9, False)

    # TON timing chart
    p.setBrush(GREEN_FILL); p.setPen(QPen(GREEN_STROKE, 2.2))
    p.drawRoundedRect(QRectF(36, 162, 728, 100), 12, 12)
    _label(p, 46, 168, 708, 20, "TON (On-Delay Timer) Waveform — waits Preset Time PT (e.g. 5 s dwell) before output Q turns ON!", GREEN_STROKE, 10)
    # Input wave
    p.setPen(QPen(BLUE_STROKE, 3.0))
    p.drawPolyline(QPolygonF([QPointF(100, 212), QPointF(180, 212), QPointF(180, 194), QPointF(540, 194), QPointF(540, 212), QPointF(700, 212)]))
    _label(p, 44, 194, 52, 20, "IN", BLUE_STROKE, 9)
    # Output wave delayed
    p.setPen(QPen(RED_STROKE, 3.0))
    p.drawPolyline(QPolygonF([QPointF(100, 246), QPointF(340, 246), QPointF(340, 228), QPointF(540, 228), QPointF(540, 246), QPointF(700, 246)]))
    _label(p, 44, 228, 52, 20, "Q", RED_STROKE, 9)
    _pill(p, 260, 226, "PT = 5 s delay!", AMBER_FILL, DARK_INK, AMBER_STROKE, 8)


MODULE_DIAGRAM_LIST: dict[str, list[str]] = {
    "l1-m1": ["pascal"],
    "l1-m2": ["continuity"],
    "l1-m3": ["reynolds"],
    "l1-m4": ["frl"],
    "l1-m5": ["frl"],
    "l2-m1": ["dcv_5_2", "neutral_centers"],
    "l2-m2": ["cylinder", "pump_families"],
    "l2-m3": ["logic", "check_qev"],
    "l2-m4": ["accumulator", "pressure_valves"],
    "l2-m5": ["pump_families", "cylinder"],
    "l3-m1": ["meter_out"],
    "l3-m2": ["direct_indirect"],
    "l3-m3": ["sync_regen", "pressure_valves"],
    "l3-m4": ["sync_regen"],
    "l3-m5": ["direct_indirect", "solenoids_timers"],
    "l4-m1": ["ladder"],
    "l4-m2": ["sensors_switches"],
    "l4-m3": ["solenoids_timers", "dcv_5_2"],
    "l4-m4": ["solenoids_timers"],
    "l4-m5": ["ladder", "frl"],
    "l5-m1": ["cascade"],
    "l5-m2": ["cascade"],
    "l5-m3": ["accumulator"],
    "l5-m4": ["cascade", "ladder"],
    "l5-m5": ["cascade", "pump_families"],
}

MODULE_DIAGRAM_KEY: dict[str, str] = {k: v[0] for k, v in MODULE_DIAGRAM_LIST.items()}


class ModuleDiagramWidget(QWidget):
    """Crisp, fixed-aspect textbook diagram painted cleanly with QPainter."""

    def __init__(self, diagram_key: str, theme: Theme, height_px: int = 286) -> None:
        super().__init__()
        self.diagram_key = diagram_key
        self.theme = theme
        self.setMinimumHeight(height_px)
        self.setMaximumHeight(height_px + 20)

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        # Always draw diagrams on crisp bright paper background so labels pop with max contrast!
        p.setBrush(QColor("#FFFFFF"))
        p.setPen(QPen(QColor(self.theme.border_strong), 1.8))
        p.drawRoundedRect(QRectF(2, 2, self.width() - 4, self.height() - 4), 12, 12)

        # Scale logical 800×280 diagram canvas smoothly to fit widget
        scale = min((self.width() - 12) / 800.0, (self.height() - 12) / 280.0)
        ox = (self.width() - 800.0 * scale) / 2.0
        oy = (self.height() - 280.0 * scale) / 2.0
        p.translate(ox, oy)
        p.scale(scale, scale)

        draw_fn = {
            "pascal": _draw_pascal_law,
            "continuity": _draw_continuity,
            "reynolds": _draw_reynolds_vg,
            "frl": _draw_frl_cavitation,
            "dcv_5_2": _draw_dcv_5_2,
            "neutral_centers": _draw_neutral_centers,
            "cylinder": _draw_cylinder_cutaway,
            "telescopic": _draw_telescopic_diag,
            "tandem": _draw_tandem_diag,
            "through_rod": _draw_through_rod_diag,
            "rodless": _draw_rodless_diag,
            "impact": _draw_impact_diag,
            "rotary": _draw_rotary_diag,
            "sac": _draw_sac_diag,
            "pump_families": _draw_pump_families,
            "logic": _draw_logic_valves,
            "check_qev": _draw_check_qev,
            "accumulator": _draw_accumulator,
            "pressure_valves": _draw_pressure_valves,
            "meter_out": _draw_meter_in_out,
            "direct_indirect": _draw_direct_indirect,
            "sync_regen": _draw_sync_regen,
            "ladder": _draw_ladder_latch,
            "sensors_switches": _draw_sensors_switches,
            "solenoids_timers": _draw_solenoids_timers,
            "cascade": _draw_cascade_plc,
        }.get(self.diagram_key, _draw_pascal_law)

        draw_fn(p, 800.0, 280.0)
