"""
Native PyQt6 QPainter ISO 1219 / IS 7513 Fluid Power Simulator & Oscilloscope.
Bright, crisp, responsive — zero browser, zero HTML!
"""

from __future__ import annotations

import copy
import math
from collections import deque
from typing import Any

from PyQt6.QtCore import QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import QBrush, QColor, QFont, QPainter, QPainterPath, QPen, QPolygonF
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from .themes import Theme


def _pressure_color(bar: float, max_bar: float, is_electric: bool = False) -> QColor:
    if is_electric:
        return QColor("#F59E0B") if bar > 12 else QColor("#94A3B8")
    ratio = max(0.0, min(1.0, bar / max(1.0, max_bar)))
    if ratio > 0.72:
        return QColor("#EF4444")  # High pressure
    if ratio > 0.35:
        return QColor("#F97316")  # Medium pressure
    if ratio > 0.08:
        return QColor("#0EA5E9")  # Low / exhaust cushion
    return QColor("#94A3B8")      # Vented


def _port_label(role: str, notation: str) -> str:
    m = {
        "supply": ("1", "P"),
        "work_a": ("4", "A"),
        "work_b": ("2", "B"),
        "exhaust_a": ("5", "T1"),
        "exhaust_b": ("3", "T2"),
        "pilot_ext": ("14", "X"),
        "pilot_ret": ("12", "Y"),
    }
    pair = m.get(role)
    if not pair:
        return role
    return pair[0] if notation == "pneumatic" else pair[1]


class SimPhysics:
    """1 kHz lumped-parameter pneumatic/hydraulic + relay/cascade solver."""

    def __init__(self) -> None:
        self.is_hydraulic = False
        self.supply_bar = 6.0
        self.meter_in_pct = 100
        self.meter_out_pct = 45
        self.reset()

    def configure(self, domain: str, supply_bar: float) -> None:
        self.is_hydraulic = domain in ("hydraulic", "electro-hydraulic")
        self.supply_bar = float(supply_bar)
        self.bore_a = 0.063 if self.is_hydraulic else 0.040
        self.rod_a = 0.032 if self.is_hydraulic else 0.016
        self.stroke_a = 0.120 if self.is_hydraulic else 0.100
        self.meter_out_pct = 70 if self.is_hydraulic else 45
        self.reset()

    def reset(self) -> None:
        self.time_s = 0.0
        self.pos_a = 0.0
        self.vel_a = 0.0
        self.p_a = 0.0
        self.p_b = self.supply_bar
        self.pos_b = 0.0
        self.vel_b = 0.0
        self.p_ba = 0.0
        self.p_bb = self.supply_bar
        self.bore_a = getattr(self, "bore_a", 0.040)
        self.rod_a = getattr(self, "rod_a", 0.016)
        self.stroke_a = getattr(self, "stroke_a", 0.100)
        self.stroke_b = 0.100
        self.spool_a = "retract"
        self.spool_b = "retract"
        self.pilot_a14 = 0.0
        self.pilot_a12 = 0.0
        self.overlap_a = False
        self.overlap_b = False
        self.k1 = False
        self.k2 = False
        self.sol_1m1 = False
        self.sol_1m2 = False
        self.sol_2m1 = False
        self.sol_2m2 = False
        self.flow_l_min = 0.0

    def step_frame(
        self,
        *,
        mode: str,
        manual_p14: bool,
        manual_p12: bool,
        start_btn: bool,
        stop_btn: bool,
        dominant_off: bool,
        substeps: int = 16,
    ) -> dict[str, Any]:
        dt = 0.001
        rho = 870.0 if self.is_hydraulic else 1.225
        cd = 0.65 if self.is_hydraulic else 0.72
        a_cap = math.pi * self.bore_a * self.bore_a * 0.25
        a_ann = math.pi * (self.bore_a * self.bore_a - self.rod_a * self.rod_a) * 0.25
        dead_vol = 1.5e-5
        max_area = 2.8e-5 if self.is_hydraulic else 1.8e-5
        area_in = max_area * max(0.06, self.meter_in_pct / 100.0)
        area_out = max_area * max(0.06, self.meter_out_pct / 100.0)
        mass = 35.0 if self.is_hydraulic else 4.5
        damp = 4500.0 if self.is_hydraulic else 120.0
        load = 18000.0 if self.is_hydraulic else 180.0

        def orifice(area: float, dp_bar: float) -> float:
            if abs(dp_bar) < 1e-6:
                return 0.0
            eff_rho = rho if self.is_hydraulic else rho * (self.supply_bar + 1.013)
            return math.copysign(cd * area * math.sqrt((2.0 * abs(dp_bar) * 1e5) / eff_rho), dp_bar)

        for _ in range(substeps):
            a0 = self.pos_a <= self.stroke_a * 0.03
            a1 = self.pos_a >= self.stroke_a * 0.97
            b0 = self.pos_b <= self.stroke_b * 0.03
            b1 = self.pos_b >= self.stroke_b * 0.97

            if mode == "manual":
                self.k1 = self.k2 = False
                self.sol_1m1 = self.sol_1m2 = self.sol_2m1 = self.sol_2m2 = False
                self.pilot_a14 = self.supply_bar if manual_p14 else 0.0
                self.pilot_a12 = self.supply_bar if manual_p12 else 0.0
                pilot_b14 = pilot_b12 = 0.0
            else:
                stop_nc = not stop_btn
                self.k1 = (
                    (stop_nc and (start_btn or self.k1))
                    if dominant_off
                    else (start_btn or (stop_nc and self.k1))
                )
                if not self.k1:
                    self.k2 = False
                    self.sol_1m1 = self.sol_1m2 = self.sol_2m1 = self.sol_2m2 = False
                elif mode == "electro_recip":
                    self.sol_1m1 = a0
                    self.sol_1m2 = a1
                    self.sol_2m1 = self.sol_2m2 = False
                else:
                    if not self.k2 and b1:
                        self.k2 = True
                    elif self.k2 and a0 and b0:
                        self.k2 = False
                    self.sol_1m1 = (not self.k2) and a0 and b0
                    self.sol_2m1 = (not self.k2) and a1
                    self.sol_2m2 = self.k2 and b1
                    self.sol_1m2 = self.k2 and b0 and a1
                self.pilot_a14 = self.supply_bar if self.sol_1m1 else 0.0
                self.pilot_a12 = self.supply_bar if self.sol_1m2 else 0.0
                pilot_b14 = self.supply_bar if self.sol_2m1 else 0.0
                pilot_b12 = self.supply_bar if self.sol_2m2 else 0.0

            p14a, p12a = self.pilot_a14 >= 1.5, self.pilot_a12 >= 1.5
            if p14a and p12a:
                self.overlap_a = True
            else:
                self.overlap_a = False
                if p14a:
                    self.spool_a = "extend"
                elif p12a:
                    self.spool_a = "retract"

            p14b, p12b = pilot_b14 >= 1.5, pilot_b12 >= 1.5
            if p14b and p12b:
                self.overlap_b = True
            else:
                self.overlap_b = False
                if p14b:
                    self.spool_b = "extend"
                elif p12b:
                    self.spool_b = "retract"

            t_pa = self.supply_bar if self.spool_a == "extend" else 0.0
            t_pb = 0.0 if self.spool_a == "extend" else self.supply_bar
            q_a = orifice(area_in if self.spool_a == "extend" else area_out, t_pa - self.p_a)
            q_b = orifice(area_out if self.spool_a == "extend" else area_in, t_pb - self.p_b)
            v_a = dead_vol + a_cap * self.pos_a
            v_b = dead_vol + a_ann * (self.stroke_a - self.pos_a)
            beta_a = 1.45e9 * 0.08 if self.is_hydraulic else 1.4 * (self.p_a + 1.013) * 1e5
            beta_b = 1.45e9 * 0.08 if self.is_hydraulic else 1.4 * (self.p_b + 1.013) * 1e5
            self.p_a = max(0.0, min(self.supply_bar * 1.15, self.p_a + (beta_a / v_a) * (q_a - a_cap * self.vel_a) * dt * 1e-5))
            self.p_b = max(0.0, min(self.supply_bar * 1.15, self.p_b + (beta_b / v_b) * (q_b + a_ann * self.vel_a) * dt * 1e-5))
            f_a, f_b = self.p_a * 1e5 * a_cap, self.p_b * 1e5 * a_ann
            f_load = math.copysign(load, self.vel_a) if abs(self.vel_a) > 1e-5 else max(-abs(f_a - f_b), min(abs(f_a - f_b), load))
            self.vel_a += ((f_a - f_b - f_load - damp * self.vel_a) / mass) * dt
            self.pos_a += self.vel_a * dt
            if self.pos_a <= 0.0:
                self.pos_a = 0.0
                self.vel_a = max(0.0, self.vel_a)
            elif self.pos_a >= self.stroke_a:
                self.pos_a = self.stroke_a
                self.vel_a = min(0.0, self.vel_a)

            if mode == "cascade_abba":
                tb1 = self.supply_bar if self.spool_b == "extend" else 0.0
                tb2 = 0.0 if self.spool_b == "extend" else self.supply_bar
                q_ba = orifice(area_in if self.spool_b == "extend" else area_out, tb1 - self.p_ba)
                q_bb = orifice(area_out if self.spool_b == "extend" else area_in, tb2 - self.p_bb)
                v_ba = dead_vol + a_cap * self.pos_b
                v_bb = dead_vol + a_ann * (self.stroke_b - self.pos_b)
                ba = 1.4 * (self.p_ba + 1.013) * 1e5
                bb = 1.4 * (self.p_bb + 1.013) * 1e5
                self.p_ba = max(0.0, min(self.supply_bar * 1.15, self.p_ba + (ba / v_ba) * (q_ba - a_cap * self.vel_b) * dt * 1e-5))
                self.p_bb = max(0.0, min(self.supply_bar * 1.15, self.p_bb + (bb / v_bb) * (q_bb + a_ann * self.vel_b) * dt * 1e-5))
                self.vel_b += ((self.p_ba * 1e5 * a_cap - self.p_bb * 1e5 * a_ann - 120.0 * self.vel_b) / mass) * dt
                self.pos_b += self.vel_b * dt
                if self.pos_b <= 0.0:
                    self.pos_b = 0.0
                    self.vel_b = max(0.0, self.vel_b)
                elif self.pos_b >= self.stroke_b:
                    self.pos_b = self.stroke_b
                    self.vel_b = min(0.0, self.vel_b)

            self.flow_l_min = max(abs(q_a), abs(q_b)) * 60_000.0
            self.time_s += dt

        return {
            "x_mm": self.pos_a * 1000.0,
            "v_mms": self.vel_a * 1000.0,
            "p_a": self.p_a,
            "p_b": self.p_b,
            "x_b_mm": self.pos_b * 1000.0,
            "flow": self.flow_l_min,
            "overlap": self.overlap_a or self.overlap_b,
        }


class SchematicCanvas(QWidget):
    """Interactive QPainter canvas drawing crisp ISO 1219 / IS 7513 symbols & live pipes."""

    def __init__(self, theme: Theme, physics: SimPhysics) -> None:
        super().__init__()
        self.theme = theme
        self.physics = physics
        self.notation = "pneumatic"
        self.nodes: list[dict[str, Any]] = []
        self.connections: list[dict[str, Any]] = []
        self._drag_node: dict[str, Any] | None = None
        self._drag_offset = QPointF(0, 0)
        self._hover_text = ""
        self._hover_pos = QPointF(0, 0)
        self.setMouseTracking(True)
        self.setMinimumHeight(340)

    def set_preset(self, preset: dict[str, Any]) -> None:
        self.nodes = copy.deepcopy(preset.get("nodes", []))
        self.connections = copy.deepcopy(preset.get("connections", []))
        self.update()

    def set_theme(self, theme: Theme) -> None:
        self.theme = theme
        self.update()

    def mousePressEvent(self, ev) -> None:  # noqa: N802
        pos = ev.position()
        for n in reversed(self.nodes):
            dx = pos.x() - n["x"]
            dy = pos.y() - n["y"]
            if abs(dx) <= 68 and abs(dy) <= 42:
                self._drag_node = n
                self._drag_offset = QPointF(dx, dy)
                break

    def mouseMoveEvent(self, ev) -> None:  # noqa: N802
        pos = ev.position()
        if self._drag_node is not None:
            self._drag_node["x"] = round((pos.x() - self._drag_offset.x()) / 20) * 20
            self._drag_node["y"] = round((pos.y() - self._drag_offset.y()) / 20) * 20
            self.update()
            return

        # Virtual hover probe on connections
        self._hover_text = ""
        for c in self.connections:
            pts = c.get("points", [])
            for i in range(len(pts) - 1):
                x1, y1 = pts[i]
                x2, y2 = pts[i + 1]
                if self._dist_to_seg(pos.x(), pos.y(), x1, y1, x2, y2) < 9.0:
                    val = self._line_value(c)
                    if c["kind"] == "electric":
                        self._hover_text = f"⚡ {c['from']}.{c['from_port']} → {c['to']}.{c['to_port']}: {val:.0f} V DC"
                    else:
                        self._hover_text = (
                            f"🔎 {c['from']}.{c['from_port']} → {c['to']}.{c['to_port']}: "
                            f"{val:.2f} bar ({val * 0.1:.2f} MPa) • {self.physics.flow_l_min:.1f} L/min"
                        )
                    self._hover_pos = pos
                    break
            if self._hover_text:
                break
        self.update()

    def mouseReleaseEvent(self, ev) -> None:  # noqa: N802
        self._drag_node = None

    def _dist_to_seg(self, px, py, x1, y1, x2, y2) -> float:
        dx, dy = x2 - x1, y2 - y1
        if dx == 0 and dy == 0:
            return math.hypot(px - x1, py - y1)
        t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
        return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))

    def _line_value(self, c: dict[str, Any]) -> float:
        if c["kind"] == "electric":
            return 24.0 if (self.physics.sol_1m1 if c["to_port"] == "14" else self.physics.sol_1m2) else 0.0
        if c["kind"] == "pilot":
            return self.physics.pilot_a14 if c["to_port"] == "14" else self.physics.pilot_a12
        if c["from"] == "src1":
            return self.physics.supply_bar
        if c["to_port"] == "A":
            return self.physics.p_a
        if c["to_port"] == "B":
            return self.physics.p_b
        return self.physics.supply_bar * 0.5

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        t = self.theme

        # Crisp drafting canvas background + subtle dots
        p.fillRect(self.rect(), QColor(t.canvas_bg))
        dot_pen = QPen(QColor(t.canvas_grid), 1.4)
        p.setPen(dot_pen)
        w, h = self.width(), self.height()
        for x in range(20, w, 20):
            for y in range(20, h, 20):
                p.drawPoint(x, y)

        # Draw connections (orthogonal pressure-colored pipes/wires)
        for c in self.connections:
            pts = c.get("points", [])
            if len(pts) < 2:
                continue
            is_elec = c["kind"] == "electric"
            val = self._line_value(c)
            col = _pressure_color(val, self.physics.supply_bar, is_elec)
            pen = QPen(col, 2.5 if is_elec else 3.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            if is_elec:
                pen.setStyle(Qt.PenStyle.DashLine)
            elif c["kind"] == "pilot":
                pen.setStyle(Qt.PenStyle.DotLine)
            p.setPen(pen)
            path = QPainterPath(QPointF(pts[0][0], pts[0][1]))
            for x, y in pts[1:]:
                path.lineTo(x, y)
            p.drawPath(path)

        # Draw ISO 1219 / IS 7513 symbols
        for n in self.nodes:
            self._draw_node(p, n)

        # Floating virtual probe tooltip
        if self._hover_text:
            p.setFont(QFont("Ubuntu Mono", 10, QFont.Weight.Bold))
            metrics = p.fontMetrics()
            tw = metrics.horizontalAdvance(self._hover_text) + 18
            th = 28
            bx = min(self.width() - tw - 10, self._hover_pos.x() + 12)
            by = max(10, self._hover_pos.y() - 36)
            p.setPen(QPen(QColor(t.accent), 1.5))
            p.setBrush(QBrush(QColor(t.bg_card)))
            p.drawRoundedRect(QRectF(bx, by, tw, th), 7, 7)
            p.setPen(QColor(t.text))
            p.drawText(QRectF(bx, by, tw, th), Qt.AlignmentFlag.AlignCenter, self._hover_text)

    def _draw_node(self, p: QPainter, n: dict[str, Any]) -> None:
        t = self.theme
        cx, cy = float(n["x"]), float(n["y"])
        nt = n["type"]
        sc = QColor(t.sym_stroke)
        fl = QColor(t.sym_fill)
        p.setFont(QFont("Ubuntu", 9, QFont.Weight.Bold))

        if nt == "cyl_dac":
            is_b = n["id"] == "cyl_b"
            pct = (self.physics.pos_b / self.physics.stroke_b) if is_b else (self.physics.pos_a / self.physics.stroke_a)
            p_a = self.physics.p_ba if is_b else self.physics.p_a
            p_b = self.physics.p_bb if is_b else self.physics.p_b
            bx, by, bw, bh = cx - 64, cy - 22, 92, 36
            p.setBrush(fl)
            p.setPen(QPen(sc, 2.2))
            p.drawRoundedRect(QRectF(bx, by, bw, bh), 3, 3)

            px = bx + 8 + pct * 52
            c_a = _pressure_color(p_a, self.physics.supply_bar)
            c_b = _pressure_color(p_b, self.physics.supply_bar)
            c_a.setAlpha(95)
            c_b.setAlpha(85)
            p.fillRect(QRectF(bx + 2, by + 2, max(2, px - bx - 2), bh - 4), c_a)
            p.fillRect(QRectF(px + 9, by + 2, max(2, bx + bw - (px + 11)), bh - 4), c_b)
            # Piston & rod
            p.setBrush(sc)
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRect(QRectF(px, by + 2, 9, bh - 4))
            p.drawRect(QRectF(px + 9, by + 13, 56, 10))
            p.drawRoundedRect(QRectF(px + 63, by + 8, 8, 20), 2, 2)
            # Port labels
            p.setPen(sc)
            p.setFont(QFont("Ubuntu Mono", 8, QFont.Weight.Bold))
            p.drawText(QRectF(bx - 4, by + bh + 1, 22, 14), Qt.AlignmentFlag.AlignCenter, _port_label("work_a", self.notation))
            p.drawText(QRectF(bx + bw - 18, by + bh + 1, 22, 14), Qt.AlignmentFlag.AlignCenter, _port_label("work_b", self.notation))

        elif nt in ("dcv_5_2", "dcv_4_2"):
            is_b = n["id"] == "dcv_b"
            spool = self.physics.spool_b if is_b else self.physics.spool_a
            overlap = self.physics.overlap_b if is_b else self.physics.overlap_a
            border_c = QColor(t.danger) if overlap else sc

            # Left & right pilot boxes
            p.setPen(QPen(border_c, 1.8))
            p.setBrush(QColor("#FDE68A") if spool == "extend" else fl)
            p.drawRect(QRectF(cx - 64, cy - 16, 22, 32))
            p.setBrush(QColor("#FECDD3") if overlap else fl)
            p.drawRect(QRectF(cx + 42, cy - 16, 22, 32))
            p.setFont(QFont("Ubuntu Mono", 8, QFont.Weight.Bold))
            p.setPen(border_c)
            p.drawText(QRectF(cx - 64, cy - 16, 22, 32), Qt.AlignmentFlag.AlignCenter, _port_label("pilot_ext", self.notation))
            p.drawText(QRectF(cx + 42, cy - 16, 22, 32), Qt.AlignmentFlag.AlignCenter, _port_label("pilot_ret", self.notation))

            # Main 2-box valve body
            p.setPen(QPen(border_c, 2.2))
            p.setBrush(QColor(t.accent_soft) if spool == "extend" else fl)
            p.drawRect(QRectF(cx - 42, cy - 22, 42, 44))
            p.setBrush(QColor(t.accent_soft) if spool == "retract" else fl)
            p.drawRect(QRectF(cx, cy - 22, 42, 44))

            # Parallel flow arrows (left box)
            p.setPen(QPen(sc, 1.8))
            p.drawLine(QPointF(cx - 30, cy + 18), QPointF(cx - 30, cy - 18))
            p.drawLine(QPointF(cx - 12, cy - 18), QPointF(cx - 12, cy + 18))
            # Crossed arrows (right box)
            p.drawLine(QPointF(cx + 10, cy + 18), QPointF(cx + 32, cy - 18))
            p.drawLine(QPointF(cx + 10, cy - 18), QPointF(cx + 32, cy + 18))

            # Supply port tag
            p.setPen(sc)
            p.drawText(QRectF(cx - 12, cy + 23, 24, 14), Qt.AlignmentFlag.AlignCenter, _port_label("supply", self.notation))

        elif nt == "air_supply":
            tri = QPolygonF([QPointF(cx, cy - 20), QPointF(cx - 18, cy + 12), QPointF(cx + 18, cy + 12)])
            p.setBrush(QColor(t.accent_soft))
            p.setPen(QPen(QColor(t.accent), 2.2))
            p.drawPolygon(tri)
            p.setBrush(QColor(t.accent))
            p.drawEllipse(QPointF(cx, cy + 1), 4, 4)

        elif nt == "hyd_pump_unit":
            p.setBrush(QColor(t.danger_soft))
            p.setPen(QPen(QColor(t.danger), 2.2))
            p.drawEllipse(QPointF(cx, cy), 20, 20)
            tri = QPolygonF([QPointF(cx, cy - 18), QPointF(cx - 8, cy - 4), QPointF(cx + 8, cy - 4)])
            p.setBrush(QColor(t.danger))
            p.drawPolygon(tri)

        elif nt == "flow_control_ow":
            pct = self.physics.meter_in_pct if n["id"] == "fc_in" else self.physics.meter_out_pct
            p.setBrush(fl)
            p.setPen(QPen(sc, 1.8))
            p.drawRoundedRect(QRectF(cx - 32, cy - 16, 64, 32), 6, 6)
            p.setPen(QPen(QColor(t.warm), 2.0))
            p.drawLine(QPointF(cx - 24, cy + 10), QPointF(cx - 10, cy - 10))
            p.setPen(sc)
            p.setFont(QFont("Ubuntu Mono", 8, QFont.Weight.Bold))
            p.drawText(QRectF(cx - 8, cy - 16, 38, 32), Qt.AlignmentFlag.AlignCenter, f"{pct}%")

        elif nt in ("relay_coil", "solenoid_coil"):
            on = (
                self.physics.k1 if nt == "relay_coil"
                else (self.physics.sol_1m1 if n["id"] == "sol1" else self.physics.sol_1m2)
            )
            p.setBrush(QColor("#FDE68A") if on else fl)
            p.setPen(QPen(QColor("#D97706") if on else sc, 2.0))
            p.drawRoundedRect(QRectF(cx - 28, cy - 16, 56, 32), 6, 6)
            p.setFont(QFont("Ubuntu Mono", 9, QFont.Weight.Bold))
            p.drawText(QRectF(cx - 28, cy - 16, 56, 32), Qt.AlignmentFlag.AlignCenter, "K1" if nt == "relay_coil" else "SOL")

        elif nt == "accumulator":
            p.setBrush(QColor(t.warm_soft))
            p.setPen(QPen(QColor(t.warm), 2.0))
            p.drawRoundedRect(QRectF(cx - 16, cy - 26, 32, 46), 14, 14)
            p.setFont(QFont("Ubuntu Mono", 9, QFont.Weight.Bold))
            p.drawText(QRectF(cx - 16, cy - 22, 32, 20), Qt.AlignmentFlag.AlignCenter, "N₂")

        elif nt == "relief_valve":
            p.setBrush(fl)
            p.setPen(QPen(sc, 1.8))
            p.drawRect(QRectF(cx - 18, cy - 18, 36, 36))
            p.setPen(QPen(QColor(t.warm), 2.0))
            p.drawLine(QPointF(cx - 10, cy + 12), QPointF(cx + 10, cy - 12))

        else:
            p.setBrush(fl)
            p.setPen(QPen(sc, 1.8))
            p.drawRoundedRect(QRectF(cx - 24, cy - 14, 48, 28), 6, 6)

        # Clean pill label below symbol
        p.setFont(QFont("Ubuntu Mono", 8, QFont.Weight.Bold))
        lbl = str(n.get("label", n["id"]))
        lw = max(46, p.fontMetrics().horizontalAdvance(lbl) + 12)
        p.setPen(QPen(QColor(t.border_strong), 1))
        p.setBrush(QColor(t.bg_card))
        p.drawRoundedRect(QRectF(cx - lw / 2, cy + 29, lw, 18), 6, 6)
        p.setPen(QColor(t.text_muted))
        p.drawText(QRectF(cx - lw / 2, cy + 29, lw, 18), Qt.AlignmentFlag.AlignCenter, lbl)


class ScopeWidget(QWidget):
    """Smooth native QPainter oscilloscope plotting x(t), v(t), P_A(t), P_B(t)."""

    def __init__(self, theme: Theme) -> None:
        super().__init__()
        self.theme = theme
        self.history: deque[dict[str, Any]] = deque(maxlen=220)
        self.stroke_max = 100.0
        self.p_max = 8.0
        self.setMinimumHeight(110)
        self.setMaximumHeight(130)

    def push(self, sample: dict[str, Any]) -> None:
        self.history.append(sample)
        self.update()

    def clear(self) -> None:
        self.history.clear()
        self.update()

    def paintEvent(self, ev) -> None:  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        t = self.theme
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor(t.canvas_bg))

        # Grid lines
        p.setPen(QPen(QColor(t.canvas_grid), 1))
        for i in range(1, 4):
            y = h * i / 4
            p.drawLine(QPointF(0, y), QPointF(w, y))
        for i in range(1, 8):
            x = w * i / 8
            p.drawLine(QPointF(x, 0), QPointF(x, h))

        if len(self.history) < 2:
            p.setPen(QColor(t.text_muted))
            p.setFont(QFont("Ubuntu Mono", 10))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Live Oscilloscope — click Run or a Pilot button to see waves!")
            return

        def plot(color: str, getter, vmin: float, vmax: float, dashed: bool = False):
            pen = QPen(QColor(color), 2.2)
            if dashed:
                pen.setStyle(Qt.PenStyle.DashLine)
            p.setPen(pen)
            path = QPainterPath()
            span = max(1e-6, vmax - vmin)
            for idx, s in enumerate(self.history):
                px = (idx / max(1, 219)) * w
                norm = max(0.0, min(1.0, (getter(s) - vmin) / span))
                py = h - 8 - norm * (h - 16)
                if idx == 0:
                    path.moveTo(px, py)
                else:
                    path.lineTo(px, py)
            p.drawPath(path)

        plot("#0284C7", lambda s: s["x_mm"], 0.0, self.stroke_max)
        plot("#059669", lambda s: s["v_mms"], -450.0, 450.0, True)
        plot("#EF4444", lambda s: s["p_a"], 0.0, self.p_max)
        plot("#F59E0B", lambda s: s["p_b"], 0.0, self.p_max)


class SimulatorTab(QWidget):
    """Complete interactive FluidSIM-lite simulator panel inside the native app."""

    def __init__(self, theme: Theme, presets: list[dict[str, Any]]) -> None:
        super().__init__()
        self.theme = theme
        self.presets = presets
        self.physics = SimPhysics()
        self.active_preset = presets[1] if len(presets) > 1 else presets[0]
        self.manual_p14 = False
        self.manual_p12 = False
        self.start_btn = False
        self.stop_btn = False
        self.running = True
        self._build_ui()
        self.load_preset(self.active_preset["id"])

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(18)

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(16, 14, 16, 14)
        root.setSpacing(10)

        # Toolbar
        top = QHBoxLayout()
        self.run_btn = QPushButton("⏸ Pause")
        self.run_btn.setObjectName("PrimaryBtn")
        self.run_btn.clicked.connect(self._toggle_run)
        reset_btn = QPushButton("↺ Reset")
        reset_btn.clicked.connect(self._reset)

        self.preset_combo = QComboBox()
        for pr in self.presets:
            self.preset_combo.addItem(f"⚡ {pr['name']}", pr["id"])
        self.preset_combo.currentIndexChanged.connect(
            lambda: self.load_preset(self.preset_combo.currentData())
        )

        self.notation_btn = QPushButton("ISO 5599 (1,2,3,4,5)")
        self.notation_btn.clicked.connect(self._toggle_notation)

        top.addWidget(self.run_btn)
        top.addWidget(reset_btn)
        top.addWidget(self.preset_combo, 1)
        top.addWidget(self.notation_btn)
        root.addLayout(top)

        # Conflict banner (hidden unless overlap occurs!)
        self.alert_banner = QFrame()
        self.alert_banner.setObjectName("AlertBanner")
        ab_lay = QHBoxLayout(self.alert_banner)
        ab_lay.setContentsMargins(12, 6, 12, 6)
        self.alert_lbl = QLabel("⚠️ Signal Overlap! Both pilot 14/X and 12/Y are pressurized — spool locked!")
        self.alert_lbl.setStyleSheet(f"color: {self.theme.danger}; font-weight: 700;")
        ab_lay.addWidget(self.alert_lbl)
        self.alert_banner.setVisible(False)
        root.addWidget(self.alert_banner)

        # Canvas + right operator panel
        mid = QHBoxLayout()
        mid.setSpacing(12)

        canvas_card = QFrame()
        canvas_card.setObjectName("Card")
        cc_lay = QVBoxLayout(canvas_card)
        cc_lay.setContentsMargins(6, 6, 6, 6)
        self.canvas = SchematicCanvas(self.theme, self.physics)
        cc_lay.addWidget(self.canvas, 1)
        hint = QLabel("💡 Drag symbols to rearrange • Hover over any pipe or wire to read live pressure, flow, or voltage!")
        hint.setObjectName("Muted")
        hint.setStyleSheet("font-size: 11px; padding: 2px 6px;")
        cc_lay.addWidget(hint)
        mid.addWidget(canvas_card, 1)

        ctrl = QFrame()
        ctrl.setObjectName("Card")
        ctrl.setFixedWidth(250)
        cl = QVBoxLayout(ctrl)
        cl.setContentsMargins(14, 14, 14, 14)
        cl.setSpacing(10)

        t_lbl = QLabel("🎮 Live Controls")
        t_lbl.setObjectName("SectionTitle")
        cl.addWidget(t_lbl)

        self.desc_lbl = QLabel("")
        self.desc_lbl.setObjectName("Muted")
        self.desc_lbl.setWordWrap(True)
        self.desc_lbl.setStyleSheet("font-size: 11px;")
        cl.addWidget(self.desc_lbl)

        p_row = QHBoxLayout()
        btn_ext = QPushButton("Extend (14)")
        btn_ext.clicked.connect(self._cmd_extend)
        btn_ret = QPushButton("Retract (12)")
        btn_ret.clicked.connect(self._cmd_retract)
        p_row.addWidget(btn_ext)
        p_row.addWidget(btn_ret)
        cl.addLayout(p_row)

        btn_ov = QPushButton("💥 Test Signal Overlap")
        btn_ov.setObjectName("DangerBtn")
        btn_ov.clicked.connect(self._cmd_overlap)
        cl.addWidget(btn_ov)

        r_lbl = QLabel("24V DC Relay Latch")
        r_lbl.setStyleSheet("font-weight: 700; margin-top: 6px;")
        cl.addWidget(r_lbl)

        r_row = QHBoxLayout()
        btn_start = QPushButton("START")
        btn_start.setObjectName("SuccessBtn")
        btn_start.pressed.connect(self._press_start)
        btn_start.released.connect(self._release_start)
        btn_stop = QPushButton("STOP")
        btn_stop.setObjectName("DangerBtn")
        btn_stop.pressed.connect(self._press_stop)
        btn_stop.released.connect(self._release_stop)
        r_row.addWidget(btn_start)
        r_row.addWidget(btn_stop)
        cl.addLayout(r_row)

        self.dom_off_chk = QCheckBox("Dominant-OFF safety latch")
        self.dom_off_chk.setChecked(True)
        cl.addWidget(self.dom_off_chk)

        led_row = QHBoxLayout()
        self.led_k1 = QLabel("K1")
        self.led_k2 = QLabel("K2")
        self.led_sol = QLabel("1M1")
        for l in (self.led_k1, self.led_k2, self.led_sol):
            l.setAlignment(Qt.AlignmentFlag.AlignCenter)
            l.setStyleSheet("border: 1px solid #CBD5E1; border-radius: 6px; padding: 3px; font-weight: 700; font-size: 11px;")
            led_row.addWidget(l)
        cl.addLayout(led_row)

        # Sliders
        self.lbl_p = QLabel("Supply: 6.0 bar")
        self.sl_p = QSlider(Qt.Orientation.Horizontal)
        self.sl_p.setRange(2, 10)
        self.sl_p.setValue(6)
        self.sl_p.valueChanged.connect(self._on_p_change)
        cl.addWidget(self.lbl_p)
        cl.addWidget(self.sl_p)

        self.lbl_out = QLabel("Meter-Out Throttle: 45%")
        self.sl_out = QSlider(Qt.Orientation.Horizontal)
        self.sl_out.setRange(10, 100)
        self.sl_out.setValue(45)
        self.sl_out.valueChanged.connect(self._on_out_change)
        cl.addWidget(self.lbl_out)
        cl.addWidget(self.sl_out)

        cl.addStretch()
        mid.addWidget(ctrl)
        root.addLayout(mid, 1)

        # Oscilloscope card
        scope_card = QFrame()
        scope_card.setObjectName("Card")
        sc_lay = QVBoxLayout(scope_card)
        sc_lay.setContentsMargins(10, 8, 10, 8)
        sc_lay.setSpacing(4)
        self.tel_lbl = QLabel("x(t): 0.0 mm   |   v(t): 0.0 mm/s   |   P_A: 0.0 bar   |   P_B: 0.0 bar   |   Flow: 0.0 L/min")
        self.tel_lbl.setStyleSheet("font-family: monospace; font-weight: 700; font-size: 12px;")
        sc_lay.addWidget(self.tel_lbl)
        self.scope = ScopeWidget(self.theme)
        sc_lay.addWidget(self.scope)
        root.addWidget(scope_card)

    def apply_theme(self, theme: Theme) -> None:
        self.theme = theme
        self.canvas.set_theme(theme)
        self.scope.theme = theme
        self.scope.update()
        self.alert_lbl.setStyleSheet(f"color: {theme.danger}; font-weight: 700;")

    def load_preset(self, preset_id: str) -> None:
        found = next((p for p in self.presets if p["id"] == preset_id), self.presets[0])
        self.active_preset = found
        self.manual_p14 = self.manual_p12 = self.start_btn = self.stop_btn = False
        self.physics.configure(found["domain"], float(found.get("supply_pressure_bar", 6.0)))
        self.canvas.notation = "hydraulic" if self.physics.is_hydraulic else "pneumatic"
        self.notation_btn.setText(
            "ISO 1219 (P,T,A,B)" if self.physics.is_hydraulic else "ISO 5599 (1,2,3,4,5)"
        )
        self.canvas.set_preset(found)
        self.desc_lbl.setText(found.get("description", ""))
        self.scope.stroke_max = self.physics.stroke_a * 1000.0
        self.scope.p_max = self.physics.supply_bar * 1.15
        self.scope.clear()
        self.sl_p.blockSignals(True)
        if self.physics.is_hydraulic:
            self.sl_p.setRange(20, 200)
            self.sl_p.setValue(int(self.physics.supply_bar))
        else:
            self.sl_p.setRange(2, 10)
            self.sl_p.setValue(int(self.physics.supply_bar))
        self.sl_p.blockSignals(False)
        self.lbl_p.setText(f"Supply: {self.physics.supply_bar:.0f} bar")
        self.sl_out.setValue(int(self.physics.meter_out_pct))
        idx = self.preset_combo.findData(found["id"])
        if idx >= 0 and idx != self.preset_combo.currentIndex():
            self.preset_combo.blockSignals(True)
            self.preset_combo.setCurrentIndex(idx)
            self.preset_combo.blockSignals(False)

    def _toggle_run(self) -> None:
        self.running = not self.running
        self.run_btn.setText("⏸ Pause" if self.running else "▶ Run")

    def _reset(self) -> None:
        self.manual_p14 = self.manual_p12 = self.start_btn = self.stop_btn = False
        self.physics.reset()
        self.scope.clear()
        self.canvas.update()

    def _toggle_notation(self) -> None:
        self.canvas.notation = "hydraulic" if self.canvas.notation == "pneumatic" else "pneumatic"
        self.notation_btn.setText(
            "ISO 1219 (P,T,A,B)" if self.canvas.notation == "hydraulic" else "ISO 5599 (1,2,3,4,5)"
        )
        self.canvas.update()

    def _cmd_extend(self) -> None:
        self.active_preset = {**self.active_preset, "control_mode": "manual"}
        self.manual_p14, self.manual_p12 = True, False

    def _cmd_retract(self) -> None:
        self.active_preset = {**self.active_preset, "control_mode": "manual"}
        self.manual_p14, self.manual_p12 = False, True

    def _cmd_overlap(self) -> None:
        self.active_preset = {**self.active_preset, "control_mode": "manual"}
        self.manual_p14, self.manual_p12 = True, True

    def _press_start(self) -> None:
        if self.active_preset.get("control_mode") in (None, "manual"):
            self.active_preset = {**self.active_preset, "control_mode": "electro_recip"}
        self.start_btn = True

    def _release_start(self) -> None:
        self.start_btn = False

    def _press_stop(self) -> None:
        self.stop_btn = True

    def _release_stop(self) -> None:
        self.stop_btn = False

    def _on_p_change(self, val: int) -> None:
        self.physics.supply_bar = float(val)
        self.scope.p_max = float(val) * 1.15
        self.lbl_p.setText(f"Supply: {val} bar")

    def _on_out_change(self, val: int) -> None:
        self.physics.meter_out_pct = val
        self.lbl_out.setText(f"Meter-Out Throttle: {val}%")

    def _tick(self) -> None:
        if not self.running:
            return
        mode = self.active_preset.get("control_mode") or "manual"
        sample = self.physics.step_frame(
            mode=mode,
            manual_p14=self.manual_p14,
            manual_p12=self.manual_p12,
            start_btn=self.start_btn,
            stop_btn=self.stop_btn,
            dominant_off=self.dom_off_chk.isChecked(),
        )
        self.scope.push(sample)
        self.canvas.update()
        self.tel_lbl.setText(
            f"x(t): {sample['x_mm']:5.1f} mm   |   v(t): {sample['v_mms']:6.1f} mm/s   |   "
            f"P_A: {sample['p_a']:5.2f} bar   |   P_B: {sample['p_b']:5.2f} bar   |   Flow: {sample['flow']:4.1f} L/min"
        )
        self.alert_banner.setVisible(bool(sample["overlap"]))

        def set_led(lbl: QLabel, on: bool, color: str):
            if on:
                lbl.setStyleSheet(f"background:{color}; color:white; border:1px solid {color}; border-radius:6px; padding:3px; font-weight:700; font-size:11px;")
            else:
                lbl.setStyleSheet("background:transparent; color:#64748B; border:1px solid #CBD5E1; border-radius:6px; padding:3px; font-weight:700; font-size:11px;")

        set_led(self.led_k1, self.physics.k1, "#059669")
        set_led(self.led_k2, self.physics.k2, "#0284C7")
        set_led(self.led_sol, self.physics.sol_1m1, "#D97706")
