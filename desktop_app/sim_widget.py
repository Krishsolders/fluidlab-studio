"""
Fully functional native PyQt6 ISO 1219 / IS 7513 Circuit Builder & Simulator!

Supports:
- Adding Pneumatic, Hydraulic & 24V DC components from the left palette
- Move / Edit Tool: drag components with auto-rubberbanding attached hoses/wires
- Wire Tool: click any circular port -> click anywhere to drop bends -> click target port
- Stretch & Reroute: select any wire to reveal draggable waypoint handles;
  double-click any wire segment to insert a new bend point!
- Delete selected wire or component, Undo, Clear, Save/Load JSON
- Real 1 kHz lumped-parameter physics, pressure colors, hover probe,
  signal-overlap alarm, and live QPainter oscilloscope!
"""

from __future__ import annotations

import copy
import json
import math
from collections import deque
from pathlib import Path
from typing import Any

from PyQt6.QtCore import QPointF, QRectF, Qt, QTimer
from PyQt6.QtGui import QBrush, QColor, QFont, QPainter, QPainterPath, QPen, QPolygonF
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from .themes import Theme

PALETTE_ITEMS = [
    ("Pneumatic", [
        ("air_supply", "FRL Source", "1"),
        ("cyl_dac", "DAC Cylinder", "A/B"),
        ("dcv_5_2", "5/2 DCV", "5/2"),
        ("flow_control_ow", "Flow Control", "%"),
        ("shuttle_or", "Shuttle (OR)", "OR"),
        ("dual_press_and", "Dual-P (AND)", "AND"),
        ("quick_exhaust", "Quick Exh.", "QEV"),
    ]),
    ("Hydraulic", [
        ("hyd_pump_unit", "HPU Pump", "P"),
        ("dcv_4_2", "4/2 DCV", "4/2"),
        ("check_valve", "Check Valve", "✓"),
        ("relief_valve", "Relief Valve", "bar"),
        ("accumulator", "N₂ Accum.", "N₂"),
    ]),
    ("Electric 24V", [
        ("rail_24v", "+24V Rail", "+24V"),
        ("rail_0v", "0V Rail", "0V"),
        ("btn_start", "START (NO)", "S1"),
        ("btn_stop", "STOP (NC)", "S0"),
        ("relay_coil", "Relay K1", "K1"),
        ("relay_k2", "Relay K2", "K2"),
        ("contact_no", "K1 NO Contact", "NO"),
        ("contact_nc", "K1 NC Contact", "NC"),
        ("limit_sw_a0", "Limit 1S1 (a0)", "a0"),
        ("limit_sw_a1", "Limit 1S2 (a1)", "a1"),
        ("solenoid_coil", "Solenoid 1M1", "1M1"),
        ("solenoid_1m2", "Solenoid 1M2", "1M2"),
        ("timer_ton", "Timer TON", "TON"),
        ("counter_ctu", "Counter CTU", "CTU"),
        ("lamp_ind", "Lamp / LED", "H1"),
    ]),
]

# Relative (dx, dy) port anchors per component type so wires snap cleanly & follow drags!
PORT_OFFSETS: dict[str, dict[str, tuple[float, float]]] = {
    "air_supply": {"1": (0, -20)},
    "hyd_pump_unit": {"P": (20, 0)},
    "cyl_dac": {"A": (-56, 14), "B": (20, 14)},
    "dcv_5_2": {"1": (0, 22), "4": (-22, -22), "2": (22, -22), "14": (-64, 0), "12": (64, 0)},
    "dcv_4_2": {"P": (0, 22), "A": (-22, -22), "B": (22, -22), "X": (-64, 0), "Y": (64, 0)},
    "flow_control_ow": {"1": (-32, 0), "2": (32, 0)},
    "shuttle_or": {"1": (-26, 0), "1'": (26, 0), "2": (0, -16)},
    "dual_press_and": {"1": (-26, 0), "1'": (26, 0), "2": (0, -16)},
    "quick_exhaust": {"1": (-26, 0), "2": (0, -16), "3": (26, 0)},
    "check_valve": {"1": (-24, 0), "2": (24, 0)},
    "relief_valve": {"P": (0, -18), "T": (0, 18)},
    "accumulator": {"P": (0, 22)},
    "relay_coil": {"A1": (-28, 0), "A2": (28, 0)},
    "relay_k2": {"A1": (-28, 0), "A2": (28, 0)},
    "solenoid_coil": {"+24V": (-28, 0), "0V": (28, 0)},
    "solenoid_1m2": {"+24V": (-28, 0), "0V": (28, 0)},
    "rail_24v": {"+24V": (0, 20), "B": (24, 0)},
    "rail_0v": {"0V": (0, -20), "B": (-24, 0)},
    "btn_start": {"1": (-26, 0), "2": (26, 0)},
    "btn_stop": {"1": (-26, 0), "2": (26, 0)},
    "contact_no": {"1": (-26, 0), "2": (26, 0)},
    "contact_nc": {"1": (-26, 0), "2": (26, 0)},
    "limit_sw_a0": {"1": (-26, 0), "2": (26, 0)},
    "limit_sw_a1": {"1": (-26, 0), "2": (26, 0)},
    "timer_ton": {"IN": (-30, 0), "Q": (30, 0)},
    "counter_ctu": {"IN": (-30, 0), "Q": (30, 0)},
    "lamp_ind": {"+24V": (-18, 0), "0V": (18, 0)},
    "pushbutton": {"1": (-24, 0), "2": (24, 0)},
}


def _pressure_color(bar: float, max_bar: float, is_electric: bool = False) -> QColor:
    if is_electric:
        return QColor("#F59E0B") if bar > 12 else QColor("#64748B")
    ratio = max(0.0, min(1.0, bar / max(1.0, max_bar)))
    if ratio > 0.72:
        return QColor("#EF4444")
    if ratio > 0.35:
        return QColor("#F97316")
    if ratio > 0.08:
        return QColor("#0EA5E9")
    return QColor("#64748B")


def _port_label(role: str, notation: str) -> str:
    m = {
        "supply": ("1", "P"),
        "work_a": ("4", "A"),
        "work_b": ("2", "B"),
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
        self.pos_a = self.vel_a = 0.0
        self.p_a = 0.0
        self.p_b = self.supply_bar
        self.pos_b = self.vel_b = 0.0
        self.p_ba = 0.0
        self.p_bb = self.supply_bar
        self.bore_a = getattr(self, "bore_a", 0.040)
        self.rod_a = getattr(self, "rod_a", 0.016)
        self.stroke_a = getattr(self, "stroke_a", 0.100)
        self.stroke_b = 0.100
        self.spool_a = self.spool_b = "retract"
        self.pilot_a14 = self.pilot_a12 = 0.0
        self.overlap_a = self.overlap_b = False
        self.k1 = self.k2 = False
        self.sol_1m1 = self.sol_1m2 = self.sol_2m1 = self.sol_2m2 = False
        self.flow_l_min = 0.0

    def step_frame(self, *, mode: str, manual_p14: bool, manual_p12: bool, start_btn: bool, stop_btn: bool, dominant_off: bool, substeps: int = 16) -> dict[str, Any]:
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
                self.k1 = self.k2 = self.sol_1m1 = self.sol_1m2 = self.sol_2m1 = self.sol_2m2 = False
                self.pilot_a14 = self.supply_bar if manual_p14 else 0.0
                self.pilot_a12 = self.supply_bar if manual_p12 else 0.0
                pilot_b14 = pilot_b12 = 0.0
            else:
                stop_nc = not stop_btn
                self.k1 = (stop_nc and (start_btn or self.k1)) if dominant_off else (start_btn or (stop_nc and self.k1))
                if not self.k1:
                    self.k2 = self.sol_1m1 = self.sol_1m2 = self.sol_2m1 = self.sol_2m2 = False
                elif mode == "electro_recip":
                    self.sol_1m1, self.sol_1m2, self.sol_2m1, self.sol_2m2 = a0, a1, False, False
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
                if p14a: self.spool_a = "extend"
                elif p12a: self.spool_a = "retract"

            p14b, p12b = pilot_b14 >= 1.5, pilot_b12 >= 1.5
            if p14b and p12b:
                self.overlap_b = True
            else:
                self.overlap_b = False
                if p14b: self.spool_b = "extend"
                elif p12b: self.spool_b = "retract"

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
            self.pos_a = max(0.0, min(self.stroke_a, self.pos_a + self.vel_a * dt))
            if self.pos_a in (0.0, self.stroke_a):
                self.vel_a = 0.0

            if mode == "cascade_abba":
                tb1 = self.supply_bar if self.spool_b == "extend" else 0.0
                tb2 = 0.0 if self.spool_b == "extend" else self.supply_bar
                q_ba = orifice(area_in if self.spool_b == "extend" else area_out, tb1 - self.p_ba)
                q_bb = orifice(area_out if self.spool_b == "extend" else area_in, tb2 - self.p_bb)
                ba = 1.4 * (self.p_ba + 1.013) * 1e5
                bb = 1.4 * (self.p_bb + 1.013) * 1e5
                self.p_ba = max(0.0, min(self.supply_bar * 1.15, self.p_ba + (ba / (dead_vol + a_cap * self.pos_b)) * (q_ba - a_cap * self.vel_b) * dt * 1e-5))
                self.p_bb = max(0.0, min(self.supply_bar * 1.15, self.p_bb + (bb / (dead_vol + a_ann * (self.stroke_b - self.pos_b))) * (q_bb + a_ann * self.vel_b) * dt * 1e-5))
                self.vel_b += ((self.p_ba * 1e5 * a_cap - self.p_bb * 1e5 * a_ann - 120.0 * self.vel_b) / mass) * dt
                self.pos_b = max(0.0, min(self.stroke_b, self.pos_b + self.vel_b * dt))
                if self.pos_b in (0.0, self.stroke_b):
                    self.vel_b = 0.0

            self.flow_l_min = max(abs(q_a), abs(q_b)) * 60_000.0
            self.time_s += dt

        return {
            "x_mm": self.pos_a * 1000.0,
            "v_mms": self.vel_a * 1000.0,
            "p_a": self.p_a,
            "p_b": self.p_b,
            "flow": self.flow_l_min,
            "overlap": self.overlap_a or self.overlap_b,
        }


class SchematicCanvas(QWidget):
    """Interactive circuit editor: drag symbols, draw wires, stretch & bend handles!"""

    def __init__(self, theme: Theme, physics: SimPhysics) -> None:
        super().__init__()
        self.theme = theme
        self.physics = physics
        self.notation = "pneumatic"
        self.tool = "select" # "select" | "wire"
        self.nodes: list[dict[str, Any]] = []
        self.connections: list[dict[str, Any]] = []
        self.undo_stack: list[str] = []

        self.selected_node_id: str | None = None
        self.selected_conn_id: str | None = None
        self._drag_node: dict[str, Any] | None = None
        self._drag_offset = QPointF(0, 0)
        self._drag_wp: tuple[dict[str, Any], int] | None = None

        # Wire drawing state
        self._wire_start: tuple[str, str, float, float] | None = None
        self._wire_waypoints: list[list[float]] = []
        self._cursor_pos = QPointF(0, 0)
        self._hover_port: tuple[str, str, float, float] | None = None
        self._hover_text = ""

        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMinimumHeight(360)

    def _snap(self, v: float) -> float:
        return round(v / 20.0) * 20.0

    def push_undo(self) -> None:
        self.undo_stack.append(json.dumps({"nodes": self.nodes, "connections": self.connections}))
        if len(self.undo_stack) > 35:
            self.undo_stack.pop(0)

    def undo(self) -> None:
        if not self.undo_stack:
            return
        data = json.loads(self.undo_stack.pop())
        self.nodes = data["nodes"]
        self.connections = data["connections"]
        self.selected_node_id = self.selected_conn_id = None
        self._wire_start = None
        self._wire_waypoints = []
        self.update()

    def set_preset(self, preset: dict[str, Any]) -> None:
        self.nodes = copy.deepcopy(preset.get("nodes", []))
        self.connections = copy.deepcopy(preset.get("connections", []))
        self.selected_node_id = self.selected_conn_id = None
        self._wire_start = None
        self._wire_waypoints = []
        self.update()

    def set_theme(self, theme: Theme) -> None:
        self.theme = theme
        self.update()

    def add_component(self, comp_type: str, label: str) -> None:
        self.push_undo()
        nid = f"n_{len(self.nodes) + 1}_{comp_type[:3]}"
        # Place neatly near center, staggered
        off = (len(self.nodes) % 6) * 20
        self.nodes.append({"id": nid, "type": comp_type, "label": label, "x": 360 + off, "y": 200 + off, "state": {}})
        self.selected_node_id = nid
        self.selected_conn_id = None
        self.update()

    def delete_selected(self) -> None:
        if self.selected_conn_id:
            self.push_undo()
            self.connections = [c for c in self.connections if c["id"] != self.selected_conn_id]
            self.selected_conn_id = None
            self.update()
        elif self.selected_node_id:
            self.push_undo()
            nid = self.selected_node_id
            self.nodes = [n for n in self.nodes if n["id"] != nid]
            self.connections = [c for c in self.connections if c["from"] != nid and c["to"] != nid]
            self.selected_node_id = None
            self.update()

    def keyPressEvent(self, ev) -> None: # noqa: N802
        if ev.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            self.delete_selected()
        elif ev.key() == Qt.Key.Key_Escape:
            self._wire_start = None
            self._wire_waypoints = []
            self.update()

    def _port_pos(self, node: dict[str, Any], port_name: str) -> tuple[float, float]:
        offsets = PORT_OFFSETS.get(node["type"], {"1": (-24, 0), "2": (24, 0)})
        dx, dy = offsets.get(port_name, (0, 0))
        return float(node["x"]) + dx, float(node["y"]) + dy

    def _find_port_at(self, pos: QPointF) -> tuple[str, str, float, float] | None:
        for n in reversed(self.nodes):
            offsets = PORT_OFFSETS.get(n["type"], {"1": (-24, 0), "2": (24, 0)})
            for pname, (dx, dy) in offsets.items():
                px, py = float(n["x"]) + dx, float(n["y"]) + dy
                if math.hypot(pos.x() - px, pos.y() - py) <= 13.0:
                    return (n["id"], pname, px, py)
        return None

    def _dist_to_seg(self, px, py, x1, y1, x2, y2) -> float:
        dx, dy = x2 - x1, y2 - y1
        if dx == 0 and dy == 0:
            return math.hypot(px - x1, py - y1)
        t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)))
        return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))

    def _find_conn_at(self, pos: QPointF) -> tuple[dict[str, Any], int] | None:
        for c in reversed(self.connections):
            pts = c.get("points", [])
            for i in range(len(pts) - 1):
                if self._dist_to_seg(pos.x(), pos.y(), pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]) < 9.0:
                    return c, i
        return None

    def mouseDoubleClickEvent(self, ev) -> None: # noqa: N802
        """Double-click ANY wire segment to insert a brand-new bend/stretch handle!"""
        pos = ev.position()
        hit = self._find_conn_at(pos)
        if hit:
            conn, seg_idx = hit
            self.push_undo()
            conn["points"].insert(seg_idx + 1, [self._snap(pos.x()), self._snap(pos.y())])
            self.selected_conn_id = conn["id"]
            self.selected_node_id = None
            self.update()

    def mousePressEvent(self, ev) -> None: # noqa: N802
        pos = ev.position()
        if ev.button() == Qt.MouseButton.RightButton:
            self._wire_start = None
            self._wire_waypoints = []
            self.update()
            return

        # WIRE TOOL: click port -> click bend corners -> click destination port!
        if self.tool == "wire":
            port = self._find_port_at(pos)
            if self._wire_start is None:
                if port:
                    self._wire_start = port
                    self._wire_waypoints = [[port[2], port[3]]]
                    self.update()
            else:
                if port and not (port[0] == self._wire_start[0] and port[1] == self._wire_start[1]):
                    self.push_undo()
                    pts = self._wire_waypoints + [[port[2], port[3]]]
                    is_elec = self._wire_start[1] in ("A1", "A2", "+24V", "0V") or port[1] in ("A1", "A2", "+24V", "0V")
                    is_pilot = self._wire_start[1] in ("12", "14", "X", "Y") or port[1] in ("12", "14", "X", "Y")
                    self.connections.append({
                        "id": f"w_{len(self.connections) + 1}_{int(pos.x())}",
                        "from": self._wire_start[0],
                        "from_port": self._wire_start[1],
                        "to": port[0],
                        "to_port": port[1],
                        "kind": "electric" if is_elec else ("pilot" if is_pilot else "fluid"),
                        "points": pts,
                    })
                    self._wire_start = None
                    self._wire_waypoints = []
                else:
                    # Drop a manual corner bend waypoint anywhere the user clicks!
                    self._wire_waypoints.append([self._snap(pos.x()), self._snap(pos.y())])
                self.update()
            return

        # SELECT / EDIT TOOL: check waypoint drag handle on selected wire first!
        if self.selected_conn_id:
            sel_c = next((c for c in self.connections if c["id"] == self.selected_conn_id), None)
            if sel_c:
                for idx, (wx, wy) in enumerate(sel_c.get("points", [])):
                    if math.hypot(pos.x() - wx, pos.y() - wy) <= 10.0:
                        self.push_undo()
                        self._drag_wp = (sel_c, idx)
                        return

        # Check node drag
        for n in reversed(self.nodes):
            if abs(pos.x() - n["x"]) <= 68 and abs(pos.y() - n["y"]) <= 42:
                self.push_undo()
                self._drag_node = n
                self._drag_offset = QPointF(pos.x() - n["x"], pos.y() - n["y"])
                self.selected_node_id = n["id"]
                self.selected_conn_id = None
                self.update()
                return

        # Check wire selection (shows draggable stretch handles!)
        hit = self._find_conn_at(pos)
        if hit:
            self.selected_conn_id = hit[0]["id"]
            self.selected_node_id = None
            self.update()
            return

        # Clicked empty canvas: deselect
        self.selected_node_id = self.selected_conn_id = None
        self.update()

    def mouseMoveEvent(self, ev) -> None: # noqa: N802
        pos = ev.position()
        self._cursor_pos = pos
        self._hover_port = self._find_port_at(pos)

        # Dragging a wire bend handle -> STRETCH & DIRECT WIRE!
        if self._drag_wp is not None:
            conn, idx = self._drag_wp
            conn["points"][idx] = [self._snap(pos.x()), self._snap(pos.y())]
            self.update()
            return

        # Dragging a component -> auto-rubberband attached wire endpoints!
        if self._drag_node is not None:
            n = self._drag_node
            n["x"] = self._snap(pos.x() - self._drag_offset.x())
            n["y"] = self._snap(pos.y() - self._drag_offset.y())
            for c in self.connections:
                pts = c.get("points", [])
                if not pts:
                    continue
                if c["from"] == n["id"]:
                    px, py = self._port_pos(n, c["from_port"])
                    pts[0] = [px, py]
                if c["to"] == n["id"]:
                    px, py = self._port_pos(n, c["to_port"])
                    pts[-1] = [px, py]
            self.update()
            return

        # Hover virtual probe on pipes/wires
        self._hover_text = ""
        hit = self._find_conn_at(pos)
        if hit and self.tool == "select":
            c = hit[0]
            val = self._line_value(c)
            if c["kind"] == "electric":
                self._hover_text = f"⚡ {c['from']}.{c['from_port']}→{c['to']}.{c['to_port']}: {val:.0f}V DC (dbl-click to bend!)"
            else:
                self._hover_text = f"🔎 {c['from']}.{c['from_port']}→{c['to']}.{c['to_port']}: {val:.2f} bar • {self.physics.flow_l_min:.1f} L/min (dbl-click to bend!)"
        self.update()

    def mouseReleaseEvent(self, ev) -> None: # noqa: N802
        self._drag_node = None
        self._drag_wp = None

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

    def paintEvent(self, ev) -> None: # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        t = self.theme

        p.fillRect(self.rect(), QColor(t.canvas_bg))
        p.setPen(QPen(QColor(t.canvas_grid), 1.4))
        for x in range(20, self.width(), 20):
            for y in range(20, self.height(), 20):
                p.drawPoint(x, y)

        # Draw all connections
        for c in self.connections:
            pts = c.get("points", [])
            if len(pts) < 2:
                continue
            is_sel = c["id"] == self.selected_conn_id
            is_elec = c["kind"] == "electric"
            col = QColor("#2563EB") if is_sel else _pressure_color(self._line_value(c), self.physics.supply_bar, is_elec)
            pen = QPen(col, 5.0 if is_sel else (2.5 if is_elec else 3.8), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            if is_elec: pen.setStyle(Qt.PenStyle.DashLine)
            elif c["kind"] == "pilot": pen.setStyle(Qt.PenStyle.DotLine)
            p.setPen(pen)
            path = QPainterPath(QPointF(pts[0][0], pts[0][1]))
            for x, y in pts[1:]:
                path.lineTo(x, y)
            p.drawPath(path)

            # Draw draggable bend/stretch waypoint handles when selected!
            if is_sel:
                for wx, wy in pts:
                    p.setBrush(QColor("#FFFFFF"))
                    p.setPen(QPen(QColor("#2563EB"), 2.4))
                    p.drawEllipse(QPointF(wx, wy), 6.5, 6.5)

        # Live rubber-band preview while routing a new wire!
        if self.tool == "wire" and self._wire_start is not None and self._wire_waypoints:
            pen = QPen(QColor(t.accent), 2.8, Qt.PenStyle.DashLine)
            p.setPen(pen)
            path = QPainterPath(QPointF(self._wire_waypoints[0][0], self._wire_waypoints[0][1]))
            for wx, wy in self._wire_waypoints[1:]:
                path.lineTo(wx, wy)
            tx = self._hover_port[2] if self._hover_port else self._snap(self._cursor_pos.x())
            ty = self._hover_port[3] if self._hover_port else self._snap(self._cursor_pos.y())
            path.lineTo(tx, ty)
            p.drawPath(path)

        # Draw symbols + selection highlight
        for n in self.nodes:
            self._draw_node(p, n)

        # Draw snap ports clearly when using Wire Tool or hovering near a port
        if self.tool == "wire" or self._hover_port is not None:
            for n in self.nodes:
                for pname, (dx, dy) in PORT_OFFSETS.get(n["type"], {"1": (-24, 0), "2": (24, 0)}).items():
                    px, py = float(n["x"]) + dx, float(n["y"]) + dy
                    is_hp = self._hover_port and self._hover_port[0] == n["id"] and self._hover_port[1] == pname
                    p.setBrush(QColor("#F59E0B") if is_hp else QColor("#FFFFFF"))
                    p.setPen(QPen(QColor(t.accent), 2.0))
                    p.drawEllipse(QPointF(px, py), 6.5 if is_hp else 4.8, 6.5 if is_hp else 4.8)

        # Hover tooltip
        if self._hover_text:
            p.setFont(QFont("Ubuntu Mono", 9, QFont.Weight.Bold))
            tw = p.fontMetrics().horizontalAdvance(self._hover_text) + 18
            bx = min(self.width() - tw - 10, self._cursor_pos.x() + 12)
            by = max(10, self._cursor_pos.y() - 34)
            p.setPen(QPen(QColor(t.accent), 1.5))
            p.setBrush(QBrush(QColor(t.bg_card)))
            p.drawRoundedRect(QRectF(bx, by, tw, 26), 6, 6)
            p.setPen(QColor(t.text))
            p.drawText(QRectF(bx, by, tw, 26), Qt.AlignmentFlag.AlignCenter, self._hover_text)

    def _draw_node(self, p: QPainter, n: dict[str, Any]) -> None:
        t = self.theme
        cx, cy = float(n["x"]), float(n["y"])
        nt = n["type"]
        is_sel = n["id"] == self.selected_node_id
        sc = QColor(t.sym_stroke)
        fl = QColor(t.sym_fill)

        if is_sel:
            p.setPen(QPen(QColor(t.accent), 2.0, Qt.PenStyle.DashLine))
            p.setBrush(QColor(t.accent_soft))
            p.drawRoundedRect(QRectF(cx - 72, cy - 34, 144, 68), 10, 10)

        if nt == "cyl_dac":
            is_b = n["id"] == "cyl_b"
            pct = (self.physics.pos_b / self.physics.stroke_b) if is_b else (self.physics.pos_a / self.physics.stroke_a)
            bx, by, bw, bh = cx - 64, cy - 22, 92, 36
            p.setBrush(fl); p.setPen(QPen(sc, 2.2))
            p.drawRoundedRect(QRectF(bx, by, bw, bh), 3, 3)
            px = bx + 8 + pct * 52
            ca = _pressure_color(self.physics.p_ba if is_b else self.physics.p_a, self.physics.supply_bar); ca.setAlpha(95)
            cb = _pressure_color(self.physics.p_bb if is_b else self.physics.p_b, self.physics.supply_bar); cb.setAlpha(85)
            p.fillRect(QRectF(bx + 2, by + 2, max(2, px - bx - 2), bh - 4), ca)
            p.fillRect(QRectF(px + 9, by + 2, max(2, bx + bw - (px + 11)), bh - 4), cb)
            p.setBrush(sc); p.setPen(Qt.PenStyle.NoPen)
            p.drawRect(QRectF(px, by + 2, 9, bh - 4))
            p.drawRect(QRectF(px + 9, by + 13, 56, 10))
            p.drawRoundedRect(QRectF(px + 63, by + 8, 8, 20), 2, 2)
            p.setPen(sc); p.setFont(QFont("Ubuntu Mono", 8, QFont.Weight.Bold))
            p.drawText(QRectF(bx - 4, by + bh + 1, 22, 14), Qt.AlignmentFlag.AlignCenter, _port_label("work_a", self.notation))
            p.drawText(QRectF(bx + bw - 18, by + bh + 1, 22, 14), Qt.AlignmentFlag.AlignCenter, _port_label("work_b", self.notation))
        elif nt in ("dcv_5_2", "dcv_4_2"):
            is_b = n["id"] == "dcv_b"
            spool = self.physics.spool_b if is_b else self.physics.spool_a
            overlap = self.physics.overlap_b if is_b else self.physics.overlap_a
            bc = QColor(t.danger) if overlap else sc
            p.setPen(QPen(bc, 1.8))
            p.setBrush(QColor("#FDE68A") if spool == "extend" else fl)
            p.drawRect(QRectF(cx - 64, cy - 16, 22, 32))
            p.setBrush(QColor("#FECDD3") if overlap else fl)
            p.drawRect(QRectF(cx + 42, cy - 16, 22, 32))
            p.setFont(QFont("Ubuntu Mono", 8, QFont.Weight.Bold)); p.setPen(bc)
            p.drawText(QRectF(cx - 64, cy - 16, 22, 32), Qt.AlignmentFlag.AlignCenter, _port_label("pilot_ext", self.notation))
            p.drawText(QRectF(cx + 42, cy - 16, 22, 32), Qt.AlignmentFlag.AlignCenter, _port_label("pilot_ret", self.notation))
            p.setPen(QPen(bc, 2.2))
            p.setBrush(QColor(t.accent_soft) if spool == "extend" else fl)
            p.drawRect(QRectF(cx - 42, cy - 22, 42, 44))
            p.setBrush(QColor(t.accent_soft) if spool == "retract" else fl)
            p.drawRect(QRectF(cx, cy - 22, 42, 44))
            p.setPen(QPen(sc, 1.8))
            p.drawLine(QPointF(cx - 30, cy + 18), QPointF(cx - 30, cy - 18))
            p.drawLine(QPointF(cx - 12, cy - 18), QPointF(cx - 12, cy + 18))
            p.drawLine(QPointF(cx + 10, cy + 18), QPointF(cx + 32, cy - 18))
            p.drawLine(QPointF(cx + 10, cy - 18), QPointF(cx + 32, cy + 18))
        elif nt == "air_supply":
            p.setBrush(QColor(t.accent_soft)); p.setPen(QPen(QColor(t.accent), 2.2))
            p.drawPolygon(QPolygonF([QPointF(cx, cy - 20), QPointF(cx - 18, cy + 12), QPointF(cx + 18, cy + 12)]))
            p.setBrush(QColor(t.accent)); p.drawEllipse(QPointF(cx, cy + 1), 4, 4)
        elif nt == "hyd_pump_unit":
            p.setBrush(QColor(t.danger_soft)); p.setPen(QPen(QColor(t.danger), 2.2))
            p.drawEllipse(QPointF(cx, cy), 20, 20)
            p.setBrush(QColor(t.danger))
            p.drawPolygon(QPolygonF([QPointF(cx, cy - 18), QPointF(cx - 8, cy - 4), QPointF(cx + 8, cy - 4)]))
        elif nt == "flow_control_ow":
            pct = self.physics.meter_in_pct if n["id"] == "fc_in" else self.physics.meter_out_pct
            p.setBrush(fl); p.setPen(QPen(sc, 1.8))
            p.drawRoundedRect(QRectF(cx - 32, cy - 16, 64, 32), 6, 6)
            p.setPen(QPen(QColor(t.warm), 2.0))
            p.drawLine(QPointF(cx - 24, cy + 10), QPointF(cx - 10, cy - 10))
            p.setPen(sc); p.setFont(QFont("Ubuntu Mono", 8, QFont.Weight.Bold))
            p.drawText(QRectF(cx - 8, cy - 16, 38, 32), Qt.AlignmentFlag.AlignCenter, f"{pct}%")
        elif nt in ("relay_coil", "relay_k2", "solenoid_coil", "solenoid_1m2"):
            on = (
                self.physics.k1 if nt == "relay_coil"
                else self.physics.k2 if nt == "relay_k2"
                else self.physics.sol_1m1 if (nt == "solenoid_coil" and n["id"] != "sol2")
                else self.physics.sol_1m2
            )
            p.setBrush(QColor("#FDE68A") if on else fl)
            p.setPen(QPen(QColor("#D97706") if on else sc, 2.0))
            p.drawRoundedRect(QRectF(cx - 28, cy - 16, 56, 32), 6, 6)
            p.setFont(QFont("Ubuntu Mono", 9, QFont.Weight.Bold))
            tag = "1M2" if n["id"] == "sol2" else {"relay_coil": "K1", "relay_k2": "K2", "solenoid_coil": "1M1", "solenoid_1m2": "1M2"}[nt]
            p.drawText(QRectF(cx - 28, cy - 16, 56, 32), Qt.AlignmentFlag.AlignCenter, tag)
        elif nt in ("rail_24v", "rail_0v"):
            col = QColor("#E11D48") if nt == "rail_24v" else QColor("#0284C7")
            p.setBrush(col); p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(QRectF(cx - 26, cy - 12, 52, 24), 6, 6)
            p.setPen(QColor("#FFFFFF")); p.setFont(QFont("Ubuntu Mono", 9, QFont.Weight.Bold))
            p.drawText(QRectF(cx - 26, cy - 12, 52, 24), Qt.AlignmentFlag.AlignCenter, "+24V" if nt == "rail_24v" else "0V")
        elif nt in ("btn_start", "btn_stop", "contact_no", "contact_nc", "limit_sw_a0", "limit_sw_a1"):
            tag_map = {"btn_start": "S1 NO", "btn_stop": "S0 NC", "contact_no": "K1 NO", "contact_nc": "K1 NC", "limit_sw_a0": "1S1 a0", "limit_sw_a1": "1S2 a1"}
            col = QColor("#059669") if "no" in nt or "start" in nt else (QColor("#E11D48") if "nc" in nt or "stop" in nt else QColor("#0284C7"))
            p.setBrush(fl); p.setPen(QPen(col, 2.0))
            p.drawRoundedRect(QRectF(cx - 26, cy - 14, 52, 28), 6, 6)
            p.setFont(QFont("Ubuntu Mono", 8, QFont.Weight.Bold)); p.setPen(col)
            p.drawText(QRectF(cx - 26, cy - 14, 52, 28), Qt.AlignmentFlag.AlignCenter, tag_map[nt])
        elif nt in ("timer_ton", "counter_ctu"):
            p.setBrush(QColor("#EDE9FE")); p.setPen(QPen(QColor("#7C3AED"), 2.0))
            p.drawRoundedRect(QRectF(cx - 30, cy - 18, 60, 36), 6, 6)
            p.setFont(QFont("Ubuntu Mono", 9, QFont.Weight.Bold)); p.setPen(QColor("#7C3AED"))
            p.drawText(QRectF(cx - 30, cy - 18, 60, 36), Qt.AlignmentFlag.AlignCenter, "TON" if nt == "timer_ton" else "CTU")
        elif nt == "lamp_ind":
            on = self.physics.k1
            p.setBrush(QColor("#FDE047") if on else fl); p.setPen(QPen(QColor("#D97706") if on else sc, 2.0))
            p.drawEllipse(QPointF(cx, cy), 18, 18)
            p.setPen(sc); p.drawLine(QPointF(cx - 12, cy - 12), QPointF(cx + 12, cy + 12)); p.drawLine(QPointF(cx + 12, cy - 12), QPointF(cx - 12, cy + 12))
        elif nt == "accumulator":
            p.setBrush(QColor(t.warm_soft)); p.setPen(QPen(QColor(t.warm), 2.0))
            p.drawRoundedRect(QRectF(cx - 16, cy - 26, 32, 46), 14, 14)
            p.setFont(QFont("Ubuntu Mono", 9, QFont.Weight.Bold))
            p.drawText(QRectF(cx - 16, cy - 22, 32, 20), Qt.AlignmentFlag.AlignCenter, "N₂")
        elif nt in ("shuttle_or", "dual_press_and", "check_valve", "quick_exhaust"):
            p.setBrush(fl); p.setPen(QPen(sc, 1.8))
            p.drawRoundedRect(QRectF(cx - 26, cy - 16, 52, 32), 6, 6)
            tag = {"shuttle_or": "OR", "dual_press_and": "AND", "check_valve": "CHK", "quick_exhaust": "QEV"}[nt]
            p.setFont(QFont("Ubuntu Mono", 9, QFont.Weight.Bold)); p.setPen(sc)
            p.drawText(QRectF(cx - 26, cy - 16, 52, 32), Qt.AlignmentFlag.AlignCenter, tag)
        else:
            p.setBrush(fl); p.setPen(QPen(sc, 1.8))
            p.drawRoundedRect(QRectF(cx - 24, cy - 14, 48, 28), 6, 6)

        p.setFont(QFont("Ubuntu Mono", 8, QFont.Weight.Bold))
        lbl = str(n.get("label", n["id"]))
        lw = max(46, p.fontMetrics().horizontalAdvance(lbl) + 12)
        p.setPen(QPen(QColor(t.border_strong), 1))
        p.setBrush(QColor(t.bg_card))
        p.drawRoundedRect(QRectF(cx - lw / 2, cy + 29, lw, 18), 6, 6)
        p.setPen(QColor(t.text_muted))
        p.drawText(QRectF(cx - lw / 2, cy + 29, lw, 18), Qt.AlignmentFlag.AlignCenter, lbl)


class ScopeWidget(QWidget):
    def __init__(self, theme: Theme) -> None:
        super().__init__()
        self.theme = theme
        self.history: deque[dict[str, Any]] = deque(maxlen=220)
        self.stroke_max = 100.0
        self.p_max = 8.0
        self.setMinimumHeight(104)
        self.setMaximumHeight(124)

    def push(self, sample: dict[str, Any]) -> None:
        self.history.append(sample)
        self.update()

    def clear(self) -> None:
        self.history.clear()
        self.update()

    def paintEvent(self, ev) -> None: # noqa: N802
        p = QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        p.fillRect(self.rect(), QColor(self.theme.canvas_bg))
        p.setPen(QPen(QColor(self.theme.canvas_grid), 1))
        for i in range(1, 4): p.drawLine(QPointF(0, h * i / 4), QPointF(w, h * i / 4))
        for i in range(1, 8): p.drawLine(QPointF(w * i / 8, 0), QPointF(w * i / 8, h))
        if len(self.history) < 2:
            p.setPen(QColor(self.theme.text_muted)); p.setFont(QFont("Ubuntu Mono", 10))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, "Live Oscilloscope — click Run or a Pilot button to see waves!")
            return
        for col, fn, vmin, vmax, dash in [
            ("#0284C7", lambda s: s["x_mm"], 0.0, self.stroke_max, False),
            ("#059669", lambda s: s["v_mms"], -450.0, 450.0, True),
            ("#EF4444", lambda s: s["p_a"], 0.0, self.p_max, False),
            ("#F59E0B", lambda s: s["p_b"], 0.0, self.p_max, False),
        ]:
            pen = QPen(QColor(col), 2.2)
            if dash: pen.setStyle(Qt.PenStyle.DashLine)
            p.setPen(pen)
            path = QPainterPath()
            span = max(1e-6, vmax - vmin)
            for idx, s in enumerate(self.history):
                px, py = (idx / 219.0) * w, h - 8 - max(0.0, min(1.0, (fn(s) - vmin) / span)) * (h - 16)
                path.moveTo(px, py) if idx == 0 else path.lineTo(px, py)
            p.drawPath(path)


class SimulatorTab(QWidget):
    def __init__(self, theme: Theme, presets: list[dict[str, Any]]) -> None:
        super().__init__()
        self.theme = theme
        self.presets = presets
        self.physics = SimPhysics()
        self.active_preset = presets[1] if len(presets) > 1 else presets[0]
        self.manual_p14 = self.manual_p12 = self.start_btn = self.stop_btn = False
        self.running = True
        self._build_ui()
        self.load_preset(self.active_preset["id"])
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(18)

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 10, 12, 10)
        root.setSpacing(8)

        # Toolbar
        top = QHBoxLayout()
        self.run_btn = QPushButton("⏸ Pause"); self.run_btn.setObjectName("PrimaryBtn")
        self.run_btn.clicked.connect(self._toggle_run)
        reset_btn = QPushButton("↺ Reset"); reset_btn.clicked.connect(self._reset)

        self.sel_tool_btn = QPushButton("✋ Move / Bend")
        self.sel_tool_btn.setObjectName("PrimaryBtn")
        self.sel_tool_btn.clicked.connect(lambda: self._set_tool("select"))
        self.wire_tool_btn = QPushButton("🔗 Wire Tool")
        self.wire_tool_btn.clicked.connect(lambda: self._set_tool("wire"))

        undo_btn = QPushButton("↶ Undo"); undo_btn.clicked.connect(lambda: self.canvas.undo())
        del_btn = QPushButton("🗑 Delete"); del_btn.setObjectName("DangerBtn"); del_btn.clicked.connect(lambda: self.canvas.delete_selected())
        save_btn = QPushButton("💾 Save"); save_btn.clicked.connect(self._save_json)
        load_btn = QPushButton("📂 Load"); load_btn.clicked.connect(self._load_json)

        self.preset_combo = QComboBox()
        for pr in self.presets:
            self.preset_combo.addItem(f"⚡ {pr['name']}", pr["id"])
        self.preset_combo.currentIndexChanged.connect(lambda: self.load_preset(self.preset_combo.currentData()))

        self.notation_btn = QPushButton("ISO 5599 (1–5)")
        self.notation_btn.clicked.connect(self._toggle_notation)

        for w in (self.run_btn, reset_btn, self.sel_tool_btn, self.wire_tool_btn, undo_btn, del_btn, save_btn, load_btn, self.notation_btn):
            top.addWidget(w)
        top.addWidget(self.preset_combo, 1)
        root.addLayout(top)

        self.alert_banner = QFrame(); self.alert_banner.setObjectName("AlertBanner")
        ab_lay = QHBoxLayout(self.alert_banner); ab_lay.setContentsMargins(12, 6, 12, 6)
        self.alert_lbl = QLabel("⚠️ Signal Overlap! Both pilot 14/X and 12/Y are pressurized — spool locked!")
        self.alert_lbl.setStyleSheet(f"color: {self.theme.danger}; font-weight: 700;")
        ab_lay.addWidget(self.alert_lbl); self.alert_banner.setVisible(False)
        root.addWidget(self.alert_banner)

        mid = QHBoxLayout(); mid.setSpacing(10)

        # Left Component Palette (click to drop onto canvas!)
        pal_w = QWidget()
        pal_lay = QVBoxLayout(pal_w); pal_lay.setContentsMargins(6, 8, 6, 8); pal_lay.setSpacing(5)
        pal_title = QLabel("➕ Add Parts")
        pal_title.setStyleSheet("font-weight: 800; font-size: 12px;")
        pal_lay.addWidget(pal_title)
        for grp, items in PALETTE_ITEMS:
            gl = QLabel(grp); gl.setObjectName("Muted"); gl.setStyleSheet("font-size: 10px; font-weight: 800; margin-top: 4px;")
            pal_lay.addWidget(gl)
            for ctype, clabel, _tag in items:
                b = QPushButton(f"+ {clabel}")
                b.setStyleSheet("text-align: left; padding: 5px 8px; font-size: 11px;")
                b.clicked.connect(lambda _c=False, ct=ctype, cl=clabel: self.canvas.add_component(ct, cl))
                pal_lay.addWidget(b)
        pal_lay.addStretch()
        pal_sa = QScrollArea(); pal_sa.setWidgetResizable(True); pal_sa.setFixedWidth(150); pal_sa.setWidget(pal_w)
        mid.addWidget(pal_sa)

        # Interactive Canvas
        cc = QFrame(); cc.setObjectName("Card")
        cc_lay = QVBoxLayout(cc); cc_lay.setContentsMargins(6, 6, 6, 6)
        self.canvas = SchematicCanvas(self.theme, self.physics)
        cc_lay.addWidget(self.canvas, 1)
        hint = QLabel("🔗 Wire Tool: click port → click corners → click target port | ✋ Move Tool: click wire to drag blue bend handles, double-click wire to add a bend!")
        hint.setObjectName("Muted"); hint.setStyleSheet("font-size: 11px; padding: 2px 6px;")
        cc_lay.addWidget(hint)
        mid.addWidget(cc, 1)

        # Right Controls
        ctrl = QFrame(); ctrl.setObjectName("Card"); ctrl.setFixedWidth(220)
        cl = QVBoxLayout(ctrl); cl.setContentsMargins(12, 12, 12, 12); cl.setSpacing(8)
        tl = QLabel("🎮 Live Controls"); tl.setObjectName("SectionTitle"); cl.addWidget(tl)
        self.desc_lbl = QLabel(""); self.desc_lbl.setObjectName("Muted"); self.desc_lbl.setWordWrap(True); self.desc_lbl.setStyleSheet("font-size: 11px;")
        cl.addWidget(self.desc_lbl)

        pr = QHBoxLayout()
        be = QPushButton("Ext (14)"); be.clicked.connect(self._cmd_extend)
        br = QPushButton("Ret (12)"); br.clicked.connect(self._cmd_retract)
        pr.addWidget(be); pr.addWidget(br); cl.addLayout(pr)

        bov = QPushButton("💥 Test Overlap"); bov.setObjectName("DangerBtn"); bov.clicked.connect(self._cmd_overlap); cl.addWidget(bov)

        rr = QHBoxLayout()
        bs = QPushButton("START"); bs.setObjectName("SuccessBtn"); bs.pressed.connect(self._press_start); bs.released.connect(self._release_start)
        bt = QPushButton("STOP"); bt.setObjectName("DangerBtn"); bt.pressed.connect(self._press_stop); bt.released.connect(self._release_stop)
        rr.addWidget(bs); rr.addWidget(bt); cl.addLayout(rr)

        self.dom_off_chk = QCheckBox("Dominant-OFF latch"); self.dom_off_chk.setChecked(True); cl.addWidget(self.dom_off_chk)

        lr = QHBoxLayout()
        self.led_k1, self.led_k2, self.led_sol = QLabel("K1"), QLabel("K2"), QLabel("1M1")
        for l in (self.led_k1, self.led_k2, self.led_sol):
            l.setAlignment(Qt.AlignmentFlag.AlignCenter)
            l.setStyleSheet("border:1px solid #CBD5E1; border-radius:6px; padding:3px; font-weight:700; font-size:11px;")
            lr.addWidget(l)
        cl.addLayout(lr)

        self.lbl_p = QLabel("Supply: 6 bar")
        self.sl_p = QSlider(Qt.Orientation.Horizontal); self.sl_p.setRange(2, 10); self.sl_p.setValue(6)
        self.sl_p.valueChanged.connect(self._on_p_change)
        cl.addWidget(self.lbl_p); cl.addWidget(self.sl_p)

        self.lbl_out = QLabel("Meter-Out: 45%")
        self.sl_out = QSlider(Qt.Orientation.Horizontal); self.sl_out.setRange(10, 100); self.sl_out.setValue(45)
        self.sl_out.valueChanged.connect(self._on_out_change)
        cl.addWidget(self.lbl_out); cl.addWidget(self.sl_out)
        cl.addStretch()
        mid.addWidget(ctrl)
        root.addLayout(mid, 1)

        sc_card = QFrame(); sc_card.setObjectName("Card")
        sc_lay = QVBoxLayout(sc_card); sc_lay.setContentsMargins(10, 6, 10, 6); sc_lay.setSpacing(3)
        self.tel_lbl = QLabel("x(t): 0.0 mm | v(t): 0.0 mm/s | P_A: 0.0 bar | P_B: 0.0 bar | Flow: 0.0 L/min")
        self.tel_lbl.setStyleSheet("font-family: monospace; font-weight: 700; font-size: 11px;")
        sc_lay.addWidget(self.tel_lbl)
        self.scope = ScopeWidget(self.theme); sc_lay.addWidget(self.scope)
        root.addWidget(sc_card)

    def _set_tool(self, tool: str) -> None:
        self.canvas.tool = tool
        self.canvas._wire_start = None
        self.canvas._wire_waypoints = []
        self.sel_tool_btn.setObjectName("PrimaryBtn" if tool == "select" else "")
        self.wire_tool_btn.setObjectName("PrimaryBtn" if tool == "wire" else "")
        for b in (self.sel_tool_btn, self.wire_tool_btn):
            b.style().unpolish(b); b.style().polish(b)
        self.canvas.update()

    def _save_json(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Save Circuit JSON", f"{self.active_preset['id']}.json", "JSON (*.json)")
        if not path:
            return
        payload = {
            "name": self.active_preset["name"],
            "domain": self.active_preset["domain"],
            "supply_pressure_bar": self.physics.supply_bar,
            "nodes": self.canvas.nodes,
            "connections": self.canvas.connections,
        }
        Path(path).write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def _load_json(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Load Circuit JSON", "", "JSON (*.json)")
        if not path:
            return
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        self.canvas.push_undo()
        self.canvas.set_preset(data)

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
        self.notation_btn.setText("ISO 1219 (P,T,A,B)" if self.physics.is_hydraulic else "ISO 5599 (1–5)")
        self.canvas.set_preset(found)
        self.desc_lbl.setText(found.get("description", ""))
        self.scope.stroke_max = self.physics.stroke_a * 1000.0
        self.scope.p_max = self.physics.supply_bar * 1.15
        self.scope.clear()
        self.sl_p.blockSignals(True)
        self.sl_p.setRange(20, 200) if self.physics.is_hydraulic else self.sl_p.setRange(2, 10)
        self.sl_p.setValue(int(self.physics.supply_bar))
        self.sl_p.blockSignals(False)
        self.lbl_p.setText(f"Supply: {self.physics.supply_bar:.0f} bar")
        self.sl_out.setValue(int(self.physics.meter_out_pct))
        idx = self.preset_combo.findData(found["id"])
        if idx >= 0 and idx != self.preset_combo.currentIndex():
            self.preset_combo.blockSignals(True); self.preset_combo.setCurrentIndex(idx); self.preset_combo.blockSignals(False)

    def _toggle_run(self) -> None:
        self.running = not self.running
        self.run_btn.setText("⏸ Pause" if self.running else "▶ Run")

    def _reset(self) -> None:
        self.manual_p14 = self.manual_p12 = self.start_btn = self.stop_btn = False
        self.physics.reset(); self.scope.clear(); self.canvas.update()

    def _toggle_notation(self) -> None:
        self.canvas.notation = "hydraulic" if self.canvas.notation == "pneumatic" else "pneumatic"
        self.notation_btn.setText("ISO 1219 (P,T,A,B)" if self.canvas.notation == "hydraulic" else "ISO 5599 (1–5)")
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

    def _release_start(self) -> None: self.start_btn = False
    def _press_stop(self) -> None: self.stop_btn = True
    def _release_stop(self) -> None: self.stop_btn = False

    def _on_p_change(self, val: int) -> None:
        self.physics.supply_bar = float(val); self.scope.p_max = float(val) * 1.15
        self.lbl_p.setText(f"Supply: {val} bar")

    def _on_out_change(self, val: int) -> None:
        self.physics.meter_out_pct = val
        self.lbl_out.setText(f"Meter-Out: {val}%")

    def _tick(self) -> None:
        if not self.running:
            return
        sample = self.physics.step_frame(
            mode=self.active_preset.get("control_mode") or "manual",
            manual_p14=self.manual_p14, manual_p12=self.manual_p12,
            start_btn=self.start_btn, stop_btn=self.stop_btn,
            dominant_off=self.dom_off_chk.isChecked(),
        )
        self.scope.push(sample); self.canvas.update()
        self.tel_lbl.setText(
            f"x(t): {sample['x_mm']:5.1f} mm | v(t): {sample['v_mms']:6.1f} mm/s | "
            f"P_A: {sample['p_a']:5.2f} bar | P_B: {sample['p_b']:5.2f} bar | Flow: {sample['flow']:4.1f} L/min"
        )
        self.alert_banner.setVisible(bool(sample["overlap"]))
        for lbl, on, col in ((self.led_k1, self.physics.k1, "#059669"), (self.led_k2, self.physics.k2, "#0284C7"), (self.led_sol, self.physics.sol_1m1, "#D97706")):
            lbl.setStyleSheet(
                f"background:{col}; color:white; border:1px solid {col}; border-radius:6px; padding:3px; font-weight:700; font-size:11px;"
                if on else "background:transparent; color:#64748B; border:1px solid #CBD5E1; border-radius:6px; padding:3px; font-weight:700; font-size:11px;"
            )
