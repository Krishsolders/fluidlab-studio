"""
Main native PyQt6 window for FluidLab Studio.
Cheerful, readable, fun to use, 100% offline-first with optional Online Boost!
"""

from __future__ import annotations

import json
import random
import threading
from pathlib import Path
from typing import Any

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDoubleSpinBox,
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSpinBox,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from .atlas_data import ATLAS_ENTRIES, AtlasDiagramWidget
from .comparisons_data import COMPARISONS, MODULE_COMPARISON_MAP
from .deep_facts import DEEP_FACTS
from .diagrams import MODULE_DIAGRAM_LIST, ModuleDiagramWidget
from .examples_bank import EXTRA_WORKED_EXAMPLES
from .extra_modules import EXTRA_LEVEL_MODULES
from .fun_content import MODULE_GUIDES, SHORT_ANSWER_QUESTIONS, latex_to_readable
from .math_render import clean_rich_text, render_equation_pixmap, sympy_rearranged_forms
from .mastery_ladder import MASTERY_LADDERS
from .plots import MODULE_PLOT_MAP, get_plot_pixmap
from .qa_assistant import answer_any_question, generate_context_questions
from .standards_page import build_standards_widget
from .textbook_content import CHAPTER_EXTRAS
from .online_service import (
    CheckResult,
    call_ai_tutor,
    check_answer_offline,
    check_answer_online,
    fetch_ddg_instant,
    fetch_keyless_qa_from_web,
    fetch_openalex_papers,
    fetch_wikipedia_summary,
    open_google_search,
    open_youtube_diagrams,
)
from .sim_widget import SimulatorTab
from .storage import ProgressStore, rank_for_xp
from .themes import DEFAULT_THEME, THEMES, Theme, build_stylesheet


def _scroll_wrap(inner: QWidget) -> QScrollArea:
    sa = QScrollArea()
    sa.setWidgetResizable(True)
    sa.setWidget(inner)
    return sa


def _clear_layout(lay) -> None:
    while lay.count():
        item = lay.takeAt(0)
        w = item.widget()
        if w is not None:
            w.hide()
            w.setParent(None)
            w.deleteLater()
        elif item.layout() is not None:
            _clear_layout(item.layout())


class FluidLabWindow(QMainWindow):
    _online_result = pyqtSignal(str, object)

    def __init__(self, repo_root: Path) -> None:
        super().__init__()
        self.repo_root = repo_root
        self.store = ProgressStore()
        saved_theme = self.store.get_setting("theme", DEFAULT_THEME)
        self.theme: Theme = THEMES.get(saved_theme, THEMES[DEFAULT_THEME])

        # Load local JSON data (offline-first!) and merge 5 extra deep modules -> 25 total!
        self.curriculum = self._load_json(repo_root / "data/seed/curriculum.json", {"levels": []})
        self.levels: list[dict[str, Any]] = self.curriculum.get("levels", [])
        for lv in self.levels:
            extra_mods = EXTRA_LEVEL_MODULES.get(lv["level"], [])
            existing_ids = {m["id"] for m in lv["modules"]}
            for em in extra_mods:
                if em["id"] not in existing_ids:
                    lv["modules"].append(em)
        self.total_modules = sum(len(lv["modules"]) for lv in self.levels)
        self.mcqs: list[dict[str, Any]] = self._load_json(repo_root / "data/seed/mcqs.json", [])
        self.presets: list[dict[str, Any]] = self._load_json(repo_root / "data/presets/presets.json", [])
        self.labs: list[dict[str, Any]] = self._discover_labs(repo_root / "data/labs")

        self.active_level = 1
        self.active_module_id = "l1-m1"
        self.mcq_filter = 0
        self.mcq_order = list(self.mcqs)
        self.short_idx = 0
        self.nav_buttons: dict[str, QPushButton] = {}
        self.active_page = "home"

        self.setWindowTitle("FluidLab Studio — Fun Fluid Power & Automation Lab")
        self.resize(1320, 840)
        self.setMinimumSize(1020, 660)

        self._online_result.connect(self._handle_online_result)
        self._build_shell()
        self.apply_theme(self.theme.key)
        self._switch_page("tracks")

    def _load_json(self, path: Path, default: Any) -> Any:
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            return default

    def _discover_labs(self, labs_dir: Path) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        if not labs_dir.exists():
            return out
        for p in sorted(labs_dir.glob("*.json")):
            if p.name == "lab_schema.json":
                continue
            data = self._load_json(p, None)
            if isinstance(data, dict) and "title" in data:
                out.append(data)
        return out

    def _all_short_questions(self) -> list[dict[str, Any]]:
        return list(SHORT_ANSWER_QUESTIONS) + self.store.list_custom_questions()

    def _build_shell(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        outer = QHBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # Left cheerful sidebar (shown ONLY inside the Pneumatics & Hydraulics track!)
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        self.sidebar.setFixedWidth(236)
        sb = QVBoxLayout(self.sidebar)
        sb.setContentsMargins(14, 16, 14, 14)
        sb.setSpacing(8)

        brand_row = QHBoxLayout()
        logo = QLabel("💧")
        logo.setStyleSheet("font-size: 26px;")
        brand_col = QVBoxLayout()
        brand_col.setSpacing(0)
        b_name = QLabel("FluidLab Studio")
        b_name.setStyleSheet("font-size: 16px; font-weight: 800;")
        b_sub = QLabel("ISO 1219 • BIS IS 7513")
        b_sub.setObjectName("Muted")
        b_sub.setStyleSheet("font-size: 11px;")
        brand_col.addWidget(b_name)
        brand_col.addWidget(b_sub)
        brand_row.addWidget(logo)
        brand_row.addLayout(brand_col, 1)
        sb.addLayout(brand_row)

        # Compact XP & Rank card
        self.rank_card = QFrame()
        self.rank_card.setObjectName("CardAlt")
        rc = QVBoxLayout(self.rank_card)
        rc.setContentsMargins(10, 8, 10, 8)
        rc.setSpacing(4)
        self.rank_lbl = QLabel("🔧 Apprentice Wrench")
        self.rank_lbl.setStyleSheet("font-weight: 700; font-size: 12px;")
        self.xp_lbl = QLabel("0 XP  •  🔥 1 day streak")
        self.xp_lbl.setObjectName("Muted")
        self.xp_lbl.setStyleSheet("font-size: 11px;")
        self.xp_bar = QProgressBar()
        self.xp_bar.setTextVisible(False)
        rc.addWidget(self.rank_lbl)
        rc.addWidget(self.xp_lbl)
        rc.addWidget(self.xp_bar)
        sb.addWidget(self.rank_card)

        sb.addSpacing(4)
        nav_items = [
            ("tracks", "←  Home (Tracks)"),
            ("home", "📊  Overview"),
            ("learn", "📚  Learn (5 Levels)"),
            ("atlas", "🧭  Cylinders && DCVs"),
            ("sim", "⚡  Simulator Lab"),
            ("practice", "🧠  Practice && Q&&A"),
            ("calc", "🧮  Quick Calculators"),
            ("labs", "🧪  Hands-On Labs"),
            ("standards", "📏  Standards Ref"),
            ("settings", "🌐  Online && Themes"),
        ]
        for key, label in nav_items:
            btn = QPushButton(label)
            btn.setObjectName("NavBtn")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _checked=False, k=key: self._switch_page(k))
            self.nav_buttons[key] = btn
            sb.addWidget(btn)

        sb.addStretch()

        # Quick theme pill & online status badge
        self.online_pill = QLabel("● Offline Ready")
        self.online_pill.setObjectName("BadgeOk")
        self.online_pill.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sb.addWidget(self.online_pill)

        quick_theme = QPushButton("🎨 Switch Theme")
        quick_theme.clicked.connect(self._cycle_theme)
        sb.addWidget(quick_theme)

        outer.addWidget(self.sidebar)

        # Page stack (Home Hub + Fluid Power track + Separate PLC Hub!)
        self.stack = QStackedWidget()
        self.pages: dict[str, QWidget] = {}

        self.tracks_page = QWidget()
        self.pages["tracks"] = _scroll_wrap(self.tracks_page)

        self.plc_page = QWidget()
        self.pages["plc"] = _scroll_wrap(self.plc_page)

        self.home_page = QWidget()
        self.pages["home"] = _scroll_wrap(self.home_page)

        self.learn_page = QWidget()
        self.pages["learn"] = self.learn_page

        self.atlas_page = QWidget()
        self.pages["atlas"] = _scroll_wrap(self.atlas_page)

        self.sim_tab = SimulatorTab(self.theme, self.presets)
        self.pages["sim"] = self.sim_tab

        self.practice_page = QWidget()
        self.pages["practice"] = self.practice_page

        self.calc_page = QWidget()
        self.pages["calc"] = _scroll_wrap(self.calc_page)

        self.labs_page = QWidget()
        self.pages["labs"] = _scroll_wrap(self.labs_page)

        self.standards_page = build_standards_widget()
        self.pages["standards"] = _scroll_wrap(self.standards_page)

        self.settings_page = QWidget()
        self.pages["settings"] = _scroll_wrap(self.settings_page)

        for key in ("tracks", "plc", "home", "learn", "atlas", "sim", "practice", "calc", "labs", "standards", "settings"):
            self.stack.addWidget(self.pages[key])

        outer.addWidget(self.stack, 1)

        self._build_tracks_ui()
        self._build_plc_ui()
        self._build_learn_ui()
        self._build_atlas_ui()
        self._build_practice_ui()
        self._build_calc_ui()
        self._build_labs_ui()
        self._build_settings_ui()
        self._refresh_xp_widgets()

    def apply_theme(self, theme_key: str) -> None:
        if theme_key not in THEMES:
            theme_key = DEFAULT_THEME
        self.theme = THEMES[theme_key]
        self.store.set_setting("theme", theme_key)
        self.setStyleSheet(build_stylesheet(self.theme))
        self.sim_tab.apply_theme(self.theme)
        self._update_online_pill()
        if self.active_page == "home":
            self._render_home()

    def _cycle_theme(self) -> None:
        keys = list(THEMES.keys())
        nxt = keys[(keys.index(self.theme.key) + 1) % len(keys)]
        self.apply_theme(nxt)

    def _is_online_enabled(self) -> bool:
        return self.store.get_setting("online_enabled", "0") == "1"

    def _update_online_pill(self) -> None:
        if self._is_online_enabled():
            self.online_pill.setText("🌐 Online Boost ON")
            self.online_pill.setObjectName("Badge")
        else:
            self.online_pill.setText("● Offline Ready")
            self.online_pill.setObjectName("BadgeOk")
        self.online_pill.style().unpolish(self.online_pill)
        self.online_pill.style().polish(self.online_pill)

    def _refresh_xp_widgets(self) -> None:
        xp = self.store.get_xp()
        streak = self.store.get_streak()
        rank, emoji, floor, nxt = rank_for_xp(xp)
        self.rank_lbl.setText(f"{emoji} {rank}")
        self.xp_lbl.setText(f"{xp} XP  •  🔥 {streak}d streak")
        self.xp_bar.setRange(0, max(1, nxt - floor))
        self.xp_bar.setValue(min(nxt - floor, xp - floor))

    def _switch_page(self, key: str) -> None:
        self.active_page = key
        # True track isolation: hide Fluid Power sidebar on Home & PLC pages!
        self.sidebar.setVisible(key not in ("tracks", "plc"))
        for k, btn in self.nav_buttons.items():
            btn.setObjectName("NavBtnActive" if k == key else "NavBtn")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        if key == "home":
            self._render_home()
        elif key == "learn":
            self._render_learn_content()
        elif key == "practice":
            self._render_mcqs()
            self._render_short_q()
        self.stack.setCurrentWidget(self.pages[key])

    # ---------- TRACK SELECTOR LAUNCHER (Extendable for Future PLC App!) ----------
    def _build_tracks_ui(self) -> None:
        lay = QVBoxLayout(self.tracks_page)
        lay.setContentsMargins(36, 36, 36, 36)
        lay.setSpacing(22)

        hdr = QLabel("Welcome to FluidLab Studio  👋")
        hdr.setStyleSheet("font-size: 28px; font-weight: 800;")
        hdr.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub = QLabel("Choose what you want to learn & simulate today — built to grow into a full Automation Suite!")
        sub.setObjectName("Muted")
        sub.setStyleSheet("font-size: 15px;")
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub.setWordWrap(True)
        lay.addWidget(hdr)
        lay.addWidget(sub)
        lay.addSpacing(8)

        row = QHBoxLayout()
        row.setSpacing(22)

        # Track 1: Pneumatics & Hydraulics (LIVE!)
        f_card = QFrame()
        f_card.setObjectName("FormulaCard")
        fl = QVBoxLayout(f_card)
        fl.setContentsMargins(28, 28, 28, 28)
        fl.setSpacing(12)
        f_ico = QLabel("💧")
        f_ico.setStyleSheet("font-size: 48px;")
        f_ico.setAlignment(Qt.AlignmentFlag.AlignCenter)
        f_badge = QLabel("●  READY NOW — 100% OFFLINE")
        f_badge.setObjectName("BadgeOk")
        f_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        f_title = QLabel("Pneumatics & Hydraulics")
        f_title.setStyleSheet("font-size: 21px; font-weight: 800;")
        f_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        f_desc = QLabel(
            f"•  {self.total_modules} Deep Student-Friendly Modules (5 Open Levels)\n"
            "•  Complete Cylinders & DCVs Airflow Atlas (All PDF Types)\n"
            "•  19 Labeled Diagrams + 6 Scientific Matplotlib Plots\n"
            "•  Interactive Wire-Bending Simulator & Oscilloscope\n"
            "•  40 Solved Examples + 12 Detailed Comparison Tables\n"
            "•  5 Essential Hands-On Labs from Combined.pdf"
        )
        f_desc.setStyleSheet("font-size: 13.5px; line-height: 1.55;")
        f_btn = QPushButton("🚀  Open Fluid Power Studio →")
        f_btn.setObjectName("PrimaryBtn")
        f_btn.setMinimumHeight(46)
        f_btn.setStyleSheet("font-size: 15px; font-weight: 800;")
        f_btn.clicked.connect(lambda: self._switch_page("home"))
        fl.addWidget(f_ico)
        fl.addWidget(f_badge, alignment=Qt.AlignmentFlag.AlignCenter)
        fl.addWidget(f_title)
        fl.addWidget(f_desc)
        fl.addStretch()
        fl.addWidget(f_btn)
        row.addWidget(f_card, 1)

        # Track 2: PLC & Industrial Automation (EXTENDABLE SLOT!)
        p_card = QFrame()
        p_card.setObjectName("ResearchCard")
        pl = QVBoxLayout(p_card)
        pl.setContentsMargins(28, 28, 28, 28)
        pl.setSpacing(12)
        p_ico = QLabel("🤖")
        p_ico.setStyleSheet("font-size: 48px;")
        p_ico.setAlignment(Qt.AlignmentFlag.AlignCenter)
        p_badge = QLabel("🚧  COMING SOON — PLUG-IN SLOT READY")
        p_badge.setObjectName("BadgeWarm")
        p_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        p_title = QLabel("PLC & Ladder Automation")
        p_title.setStyleSheet("font-size: 21px; font-weight: 800;")
        p_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        p_desc = QLabel(
            "•  Architecture already decoupled via VirtualIOBus!\n"
            "•  Planned: Full IEC 61131-3 Ladder Logic Simulator\n"
            "•  Planned: Timers (TON / TOF / TONR) & Counters (CTU / CTD)\n"
            "•  Planned: Memory Coils (M-bits) & Structured Text (ST)\n"
            "•  Planned: Direct Siemens LOGO! Lab Import (UNIT-5 PDF)\n"
            "•  Click below to jump to the PLC Bridge lesson today!"
        )
        p_desc.setStyleSheet("font-size: 13.5px; line-height: 1.55;")
        p_btn = QPushButton("🤖  Open PLC Workspace →")
        p_btn.setMinimumHeight(46)
        p_btn.setStyleSheet("font-size: 14px; font-weight: 700;")
        p_btn.clicked.connect(lambda: self._switch_page("plc"))
        pl.addWidget(p_ico)
        pl.addWidget(p_badge, alignment=Qt.AlignmentFlag.AlignCenter)
        pl.addWidget(p_title)
        pl.addWidget(p_desc)
        pl.addStretch()
        pl.addWidget(p_btn)
        row.addWidget(p_card, 1)

        lay.addLayout(row)
        lay.addStretch()

    # ---------- SEPARATE PLC TRACK WORKSPACE (ZERO Pneumatics Clutter!) ----------
    def _build_plc_ui(self) -> None:
        lay = QVBoxLayout(self.plc_page)
        lay.setContentsMargins(36, 26, 36, 36)
        lay.setSpacing(18)

        top = QHBoxLayout()
        back_b = QPushButton("←  Back to Home")
        back_b.clicked.connect(lambda: self._switch_page("tracks"))
        theme_b = QPushButton("🎨 Switch Theme")
        theme_b.clicked.connect(self._cycle_theme)
        top.addWidget(back_b)
        top.addStretch()
        top.addWidget(theme_b)
        lay.addLayout(top)

        hero = QFrame(); hero.setObjectName("ResearchCard")
        hl = QVBoxLayout(hero); hl.setContentsMargins(28, 24, 28, 24); hl.setSpacing(10)
        b = QLabel("🚧  PLC TRACK — READY TO BUILD & PLUG IN")
        b.setObjectName("BadgeWarm")
        ht = QLabel("🤖  PLC & Industrial Automation Workspace")
        ht.setStyleSheet("font-size: 26px; font-weight: 800;")
        hs = QLabel(
            "This workspace is intentionally separate from Pneumatics & Hydraulics so each track stays focused! "
            "Our Rust core already decouples physics behind VirtualIOBus + ControlEngine — ready for a full IEC 61131-3 PLC engine."
        )
        hs.setWordWrap(True); hs.setStyleSheet("font-size: 14.5px;")
        hl.addWidget(b, alignment=Qt.AlignmentFlag.AlignLeft)
        hl.addWidget(ht)
        hl.addWidget(hs)
        lay.addWidget(hero)

        grid = QGridLayout(); grid.setSpacing(14)
        cards = [
            ("🔄 Deterministic Scan Cycle", "Input Image (DI/AI) → Execute Program → Output Image (DO/AO) → Watchdog in 1–10 ms."),
            ("🪜 Ladder Logic Editor (Planned)", "Drag NO/NC contacts, coils, seal-in latches & live green power-rail highlighting."),
            ("⏱️ Timers & Counters (Planned)", "TON, TOF, TONR retentive timers plus CTU, CTD, CTUD batch counters matching UNIT-5 LOGO! labs."),
            ("🧩 Structured Text & M-Bits (Planned)", "Internal memory coils (%M0.0–%M15.7), IF/THEN/ELSE Structured Text, and saved .lld projects."),
        ]
        for idx, (ct, cb) in enumerate(cards):
            c = QFrame(); c.setObjectName("Card")
            cl = QVBoxLayout(c); cl.setContentsMargins(18, 16, 18, 16)
            lbl_t = QLabel(f"<b>{ct}</b>"); lbl_t.setStyleSheet("font-size: 15px;")
            lbl_b = QLabel(cb); lbl_b.setWordWrap(True); lbl_b.setObjectName("Muted")
            cl.addWidget(lbl_t); cl.addWidget(lbl_b)
            grid.addWidget(c, idx // 2, idx % 2)
        lay.addLayout(grid)

        go_row = QHBoxLayout()
        home_btn = QPushButton("💧  Switch to Pneumatics && Hydraulics at Home")
        home_btn.setObjectName("PrimaryBtn")
        home_btn.clicked.connect(lambda: self._switch_page("tracks"))
        go_row.addWidget(home_btn)
        go_row.addStretch()
        lay.addLayout(go_row)
        lay.addStretch()

    # ---------- PAGE 1: HOME DASHBOARD ----------
    def _render_home(self) -> None:
        if self.home_page.layout() is None:
            QVBoxLayout(self.home_page)
        lay = self.home_page.layout()
        _clear_layout(lay)
        lay.setContentsMargins(28, 24, 28, 28)
        lay.setSpacing(18)

        # Cheerful Hero Card
        hero = QFrame()
        hero.setObjectName("FormulaCard")
        hl = QHBoxLayout(hero)
        hl.setContentsMargins(22, 18, 22, 18)
        left = QVBoxLayout()
        title = QLabel("Welcome back, Future Automation Wizard! 👋")
        title.setObjectName("Title")
        sub = QLabel(
            "Engineering is hard enough — learning hydraulics, pneumatics & PLCs should feel clear, "
            "visual, and actually fun. Every level is open right now, zero locks!"
        )
        sub.setWordWrap(True)
        sub.setStyleSheet("font-size: 13px;")
        btn_row = QHBoxLayout()
        b_sim = QPushButton("⚡ Play in Simulator")
        b_sim.setObjectName("PrimaryBtn")
        b_sim.clicked.connect(lambda: self._switch_page("sim"))
        b_learn = QPushButton("📚 Jump to Lessons")
        b_learn.clicked.connect(lambda: self._switch_page("learn"))
        b_qa = QPushButton("🧠 Practice && Check Answers")
        b_qa.clicked.connect(lambda: self._switch_page("practice"))
        btn_row.addWidget(b_sim)
        btn_row.addWidget(b_learn)
        btn_row.addWidget(b_qa)
        btn_row.addStretch()
        left.addWidget(title)
        left.addWidget(sub)
        left.addSpacing(6)
        left.addLayout(btn_row)
        hl.addLayout(left, 1)
        lay.addWidget(hero)

        # Stats Row
        right_m, total_m = self.store.mcq_stats()
        stats_grid = QGridLayout()
        stats_grid.setSpacing(12)
        stat_items = [
            ("📚", f"{self.store.completed_count()} / {self.total_modules}", "Modules Learned", "BadgeOk"),
            ("🧠", f"{right_m} / {max(total_m, len(self.mcqs))}", "MCQs Solved", "Badge"),
            ("✍️", str(self.store.typed_attempts_count()), "Typed Answers Checked", "BadgeWarm"),
            ("🔥", f"{self.store.get_streak()} day(s)", "Study Streak", "BadgeWarm"),
        ]
        for col, (ico, val, lbl, badge) in enumerate(stat_items):
            card = QFrame()
            card.setObjectName("Card")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(16, 14, 16, 14)
            v = QLabel(f"{ico}  {val}")
            v.setStyleSheet("font-size: 20px; font-weight: 800;")
            lb = QLabel(lbl)
            lb.setObjectName(badge)
            lb.setMaximumWidth(170)
            cl.addWidget(v)
            cl.addWidget(lb)
            stats_grid.addWidget(card, 0, col)
        lay.addLayout(stats_grid)

        # Open 5 Levels Grid
        sec = QLabel("🗺️  Pick Any Level — All 5 Are Open!")
        sec.setObjectName("SectionTitle")
        lay.addWidget(sec)

        lvl_colors = ["💧", "⚙️", "🔄", "🔌", "🚀"]
        grid = QGridLayout()
        grid.setSpacing(14)
        for idx, lv in enumerate(self.levels):
            card = QFrame()
            card.setObjectName("Card")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(16, 14, 16, 14)
            cl.setSpacing(6)
            top = QHBoxLayout()
            badge = QLabel(f"{lvl_colors[idx % 5]}  LEVEL {lv['level']}")
            badge.setObjectName("Badge")
            done_in_lv = sum(1 for m in lv["modules"] if self.store.get_module(m["id"])["completed"])
            cnt = QLabel(f"{done_in_lv}/{len(lv['modules'])} done")
            cnt.setObjectName("Muted")
            cnt.setStyleSheet("font-size: 11px; font-weight: 700;")
            top.addWidget(badge)
            top.addStretch()
            top.addWidget(cnt)
            t = QLabel(lv["title"])
            t.setStyleSheet("font-size: 14px; font-weight: 700;")
            t.setWordWrap(True)
            s = QLabel(lv["subtitle"])
            s.setObjectName("Muted")
            s.setWordWrap(True)
            s.setStyleSheet("font-size: 12px;")
            go = QPushButton(f"Explore Level {lv['level']} →")
            go.clicked.connect(
                lambda _c=False, ln=lv["level"], mid=lv["modules"][0]["id"]: self._open_module(ln, mid)
            )
            cl.addLayout(top)
            cl.addWidget(t)
            cl.addWidget(s)
            cl.addStretch()
            cl.addWidget(go)
            grid.addWidget(card, idx // 3, idx % 3)
        lay.addLayout(grid)
        lay.addStretch()

    def _open_module(self, level_num: int, module_id: str) -> None:
        self.active_level = level_num
        self.active_module_id = module_id
        self._switch_page("learn")

    # ---------- PAGE 2: LEARN ----------
    def _build_learn_ui(self) -> None:
        lay = QHBoxLayout(self.learn_page)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        rail_wrap = QWidget()
        rail_wrap.setFixedWidth(268)
        self.learn_rail_lay = QVBoxLayout(rail_wrap)
        self.learn_rail_lay.setContentsMargins(12, 14, 10, 14)
        self.learn_rail_lay.setSpacing(6)
        rail_sa = _scroll_wrap(rail_wrap)
        rail_sa.setFixedWidth(274)
        lay.addWidget(rail_sa)

        self.learn_scroll = QScrollArea()
        self.learn_scroll.setWidgetResizable(True)
        self.learn_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.learn_content_w = QWidget()
        self.learn_content_lay = QVBoxLayout(self.learn_content_w)
        self.learn_scroll.setWidget(self.learn_content_w)
        lay.addWidget(self.learn_scroll, 1)

    def _render_learn_content(self) -> None:
        _clear_layout(self.learn_rail_lay)
        hdr = QLabel("All 5 Levels (Open)")
        hdr.setStyleSheet("font-weight: 800; font-size: 13px;")
        self.learn_rail_lay.addWidget(hdr)

        for lv in self.levels:
            is_cur = lv["level"] == self.active_level
            lb = QPushButton(f"L{lv['level']}: {lv['title'][:26].replace('&', '&&')}")
            lb.setObjectName("NavBtnActive" if is_cur else "NavBtn")
            lb.clicked.connect(
                lambda _c=False, ln=lv["level"], mid=lv["modules"][0]["id"]: self._open_module(ln, mid)
            )
            self.learn_rail_lay.addWidget(lb)
            if is_cur:
                for m in lv["modules"]:
                    done = self.store.get_module(m["id"])["completed"]
                    mark = "✅ " if done else "○ "
                    mb = QPushButton(f"   {mark}{m['title'][:28].replace('&', '&&')}")
                    mb.setStyleSheet(
                        f"text-align:left; font-size:11px; padding:5px 8px; border-radius:8px; "
                        f"border:1px solid {self.theme.accent if m['id'] == self.active_module_id else 'transparent'}; "
                        f"background:{self.theme.accent_soft if m['id'] == self.active_module_id else 'transparent'};"
                    )
                    mb.clicked.connect(
                        lambda _c=False, ln=lv["level"], mid=m["id"]: self._open_module(ln, mid)
                    )
                    self.learn_rail_lay.addWidget(mb)
        self.learn_rail_lay.addStretch()

        self.learn_content_w = QWidget()
        self.learn_content_lay = QVBoxLayout(self.learn_content_w)
        self.learn_content_lay.setContentsMargins(24, 18, 28, 28)
        self.learn_content_lay.setSpacing(14)
        lv = next((x for x in self.levels if x["level"] == self.active_level), self.levels[0])
        mod = next((x for x in lv["modules"] if x["id"] == self.active_module_id), lv["modules"][0])
        guide = MODULE_GUIDES.get(mod["id"], {})
        state = self.store.get_module(mod["id"])

        # Header + Action buttons (clean, jargon-free — standards live in the Standards tab!)
        badges = QHBoxLayout()
        b_lv = QLabel(f"Level {lv['level']}  •  Student-Friendly Guide")
        b_lv.setObjectName("Badge")
        badges.addWidget(b_lv)
        badges.addStretch()
        self.learn_content_lay.addLayout(badges)

        title = QLabel(f"{guide.get('emoji', '📖')}  {mod['title']}")
        title.setObjectName("Title")
        title.setWordWrap(True)
        self.learn_content_lay.addWidget(title)

        actions = QHBoxLayout()
        btn_online = QPushButton("🌐 Dig Deeper Online")
        btn_online.clicked.connect(lambda: self._open_online_lookup(mod["title"]))
        btn_bm = QPushButton("★ Saved" if state["bookmarked"] else "☆ Bookmark")
        btn_bm.clicked.connect(lambda: self._toggle_bookmark(mod["id"]))
        btn_done = QPushButton("✅ Learned!" if state["completed"] else "Mark Learned (+25 XP)")
        btn_done.setObjectName("SuccessBtn" if not state["completed"] else "")
        btn_done.clicked.connect(lambda: self._mark_learned(mod["id"]))
        actions.addWidget(btn_online)
        actions.addWidget(btn_bm)
        actions.addWidget(btn_done)
        actions.addStretch()
        self.learn_content_lay.addLayout(actions)

        # Fun TL;DR + Everyday Analogy!
        if guide:
            ac = QFrame()
            ac.setObjectName("AnalogyCard")
            al = QVBoxLayout(ac)
            al.setContentsMargins(18, 14, 18, 14)
            t1 = QLabel(f"⚡ TL;DR in 10 seconds:  {guide.get('tldr', '')}")
            t1.setWordWrap(True)
            t1.setStyleSheet("font-size: 14px; font-weight: 800;")
            t2 = QLabel(f"💡 Everyday Analogy:  {guide.get('analogy', '')}")
            t2.setWordWrap(True)
            t2.setStyleSheet("font-size: 13px; margin-top: 4px;")
            al.addWidget(t1)
            al.addWidget(t2)
            self.learn_content_lay.addWidget(ac)

        # BIG LABELED TEXTBOOK DIAGRAMS (1 or 2 per lesson!)
        dkeys = MODULE_DIAGRAM_LIST.get(mod["id"], ["pascal"])
        for d_idx, dkey in enumerate(dkeys, 1):
            diag_card = QFrame()
            diag_card.setObjectName("Card")
            dl = QVBoxLayout(diag_card)
            dl.setContentsMargins(14, 12, 14, 12)
            dl.setSpacing(6)
            dh_row = QHBoxLayout()
            dh = QLabel(f"🖼️  Figure {lv['level']}.{d_idx} — Labeled Visual Diagram")
            dh.setObjectName("SectionTitle")
            zoom_btn = QPushButton("🔍 Zoom Full Screen")
            zoom_btn.clicked.connect(lambda _c=False, dk=dkey, mt=mod["title"]: self._zoom_diagram(dk, mt))
            dh_row.addWidget(dh)
            dh_row.addStretch()
            dh_row.addWidget(zoom_btn)
            dl.addLayout(dh_row)
            dl.addWidget(ModuleDiagramWidget(dkey, self.theme, height_px=296))
            self.learn_content_lay.addWidget(diag_card)

        # Progressive Mastery Ladder (Basic -> Intermediate -> Master)
        ladder = MASTERY_LADDERS.get(mod["id"])
        if ladder:
            lc = QFrame()
            lc.setObjectName("Card")
            ll = QVBoxLayout(lc)
            ll.setContentsMargins(16, 12, 16, 12)
            ll.setSpacing(6)
            ll.addWidget(QLabel("<b>📶  Progressive Mastery Ladder (Basic → Intermediate → Master)</b>"))
            tier_row = QHBoxLayout()
            tier_row.setSpacing(8)
            for lbl_t, txt_t, bg_t, bd_t in [
                ("🟢 BASIC — Start Here", ladder[0], self.theme.success_soft, self.theme.success),
                ("🟡 INTERMEDIATE — Exam & Lab", ladder[1], self.theme.warm_soft, self.theme.warm),
                ("🟣 MASTER — Industry Pro", ladder[2], self.theme.purple_soft, self.theme.purple),
            ]:
                tb = QFrame()
                tb.setStyleSheet(f"background:{bg_t}; border:1.5px solid {bd_t}; border-radius:10px;")
                tbl = QVBoxLayout(tb)
                tbl.setContentsMargins(10, 8, 10, 8)
                th = QLabel(f"<b>{lbl_t}</b>")
                th.setStyleSheet(f"color:{bd_t}; font-size:11px; border:none; background:transparent;")
                tbody = QLabel(clean_rich_text(txt_t))
                tbody.setTextFormat(Qt.TextFormat.RichText)
                tbody.setWordWrap(True)
                tbody.setStyleSheet("font-size:11.5px; border:none; background:transparent;")
                tbl.addWidget(th)
                tbl.addWidget(tbody)
                tier_row.addWidget(tb, 1)
            ll.addLayout(tier_row)
            self.learn_content_lay.addWidget(lc)

        extra = CHAPTER_EXTRAS.get(mod["id"])
        if extra and extra.get("objectives"):
            oc = QFrame()
            oc.setObjectName("CardAlt")
            ol = QVBoxLayout(oc)
            ol.setContentsMargins(18, 12, 18, 12)
            ol.addWidget(QLabel("<b>🎯 What You'll Master in This Lesson</b>"))
            for obj in extra["objectives"]:
                ob = QLabel(f"  ✓  {obj}")
                ob.setWordWrap(True)
                ol.addWidget(ob)
            self.learn_content_lay.addWidget(oc)

        # Clean theory cards (larger student-friendly text!)
        for sec in mod.get("sections", []):
            card = QFrame()
            card.setObjectName("Card")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(18, 14, 18, 14)
            h = QLabel(sec["heading"])
            h.setObjectName("SectionTitle")
            b = QLabel(clean_rich_text(sec["body"]))
            b.setTextFormat(Qt.TextFormat.RichText)
            b.setWordWrap(True)
            b.setStyleSheet("font-size: 14.5px; line-height: 1.6;")
            cl.addWidget(h)
            cl.addWidget(b)
            self.learn_content_lay.addWidget(card)

        # REAL TEXTBOOK-TYPESET EQUATIONS (rendered via matplotlib mathtext + SymPy!)
        if mod.get("formulas"):
            fc = QFrame()
            fc.setObjectName("FormulaCard")
            fl = QVBoxLayout(fc)
            fl.setContentsMargins(18, 14, 18, 14)
            fl.setSpacing(6)
            fh = QLabel("🧮  Key Equations (Typeset Textbook Math)")
            fh.setObjectName("SectionTitle")
            fl.addWidget(fh)
            for fm in mod["formulas"]:
                lbl = QLabel(f"<b>• {fm['label']}:</b>")
                fl.addWidget(lbl)
                pm = render_equation_pixmap(fm["latex"], fg_color=self.theme.text, fontsize=14)
                if pm is not None:
                    eq_lbl = QLabel()
                    eq_lbl.setPixmap(pm)
                    eq_lbl.setStyleSheet("padding: 4px 10px;")
                    fl.addWidget(eq_lbl)
                else:
                    eq = QLabel(latex_to_readable(fm["latex"]))
                    eq.setWordWrap(True)
                    eq.setStyleSheet("font-family: monospace; font-size: 14px; font-weight: 700; padding: 4px 10px;")
                    fl.addWidget(eq)

            # Bonus SymPy rearranged algebra forms!
            sym_forms = sympy_rearranged_forms().get(mod["id"])
            if sym_forms:
                sh = QLabel("<b>🔀 Rearranged Forms (Generated live with SymPy):</b>")
                sh.setStyleSheet("margin-top: 6px; font-size: 12px;")
                fl.addWidget(sh)
                sr = QHBoxLayout()
                for s_lbl, s_tex in sym_forms:
                    box = QFrame()
                    box.setObjectName("Card")
                    bl = QVBoxLayout(box)
                    bl.setContentsMargins(10, 6, 10, 6)
                    sl = QLabel(s_lbl)
                    sl.setObjectName("Muted")
                    sl.setStyleSheet("font-size: 10px; font-weight: 700;")
                    bl.addWidget(sl)
                    spm = render_equation_pixmap(s_tex, fg_color=self.theme.accent, fontsize=12)
                    if spm is not None:
                        p_lbl = QLabel(); p_lbl.setPixmap(spm); bl.addWidget(p_lbl)
                    sr.addWidget(box)
                fl.addLayout(sr)
            self.learn_content_lay.addWidget(fc)

        # REAL SCIENTIFIC MATPLOTLIB PLOT (where available!)
        plot_key = MODULE_PLOT_MAP.get(mod["id"])
        if plot_key:
            ppm = get_plot_pixmap(plot_key)
            if ppm is not None:
                pc = QFrame()
                pc.setObjectName("Card")
                pl = QVBoxLayout(pc)
                pl.setContentsMargins(14, 12, 14, 12)
                pl.addWidget(QLabel("<b>📈  Interactive Engineering Graph (High-DPI Matplotlib Plot)</b>"))
                img_lbl = QLabel()
                img_lbl.setPixmap(ppm.scaledToWidth(760, Qt.TransformationMode.SmoothTransformation))
                img_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
                pl.addWidget(img_lbl)
                self.learn_content_lay.addWidget(pc)

        # Detailed 6–7 Point Differentiation Table (where available!)
        cmp_key = MODULE_COMPARISON_MAP.get(mod["id"])
        cmp_data = COMPARISONS.get(cmp_key) if cmp_key else None
        if cmp_data:
            cc_f = QFrame()
            cc_f.setObjectName("Card")
            cc_l = QVBoxLayout(cc_f)
            cc_l.setContentsMargins(18, 14, 18, 14)
            cc_h = QLabel(f"⚖️  {cmp_data['title']}")
            cc_h.setObjectName("SectionTitle")
            cc_l.addWidget(cc_h)
            ctw = QTableWidget(len(cmp_data["rows"]), len(cmp_data["headers"]))
            ctw.setHorizontalHeaderLabels(cmp_data["headers"])
            ctw.verticalHeader().setVisible(False)
            ctw.setWordWrap(True)
            ctw.setTextElideMode(Qt.TextElideMode.ElideNone)
            for r_i, row in enumerate(cmp_data["rows"]):
                for c_i, val in enumerate(row):
                    ctw.setItem(r_i, c_i, QTableWidgetItem(str(val)))
            ctw.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
            for r_i in range(len(cmp_data["rows"])):
                ctw.setRowHeight(r_i, 52)
            ctw.setMinimumHeight(42 + 52 * len(cmp_data["rows"]))
            cc_l.addWidget(ctw)
            self.learn_content_lay.addWidget(cc_f)

        # Comparison table (from curriculum seed if different)
        tbl_data = mod.get("table")
        if tbl_data and not cmp_data:
            tc = QFrame()
            tc.setObjectName("Card")
            tl = QVBoxLayout(tc)
            tl.setContentsMargins(18, 14, 18, 14)
            th = QLabel(f"📊  {tbl_data['caption']}")
            th.setObjectName("SectionTitle")
            tl.addWidget(th)
            tw = QTableWidget(len(tbl_data["rows"]), len(tbl_data["headers"]))
            tw.setHorizontalHeaderLabels(tbl_data["headers"])
            for r_i, row in enumerate(tbl_data["rows"]):
                for c_i, val in enumerate(row):
                    tw.setItem(r_i, c_i, QTableWidgetItem(str(val)))
            tw.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
            tw.setMinimumHeight(min(220, 42 + 32 * len(tbl_data["rows"])))
            tl.addWidget(tw)
            self.learn_content_lay.addWidget(tc)

        # Real-world card
        rw = QFrame()
        rw.setObjectName("RealWorldCard")
        rl = QVBoxLayout(rw)
        rl.setContentsMargins(18, 14, 18, 14)
        rh = QLabel("🏭  Where You Actually See This in Real Life")
        rh.setStyleSheet("font-weight: 800; font-size: 13px;")
        rb = QLabel(mod.get("real_world", ""))
        rb.setWordWrap(True)
        rl.addWidget(rh)
        rl.addWidget(rb)
        if guide.get("try_it"):
            ti = QLabel(f"🎯 Try it right now: {guide['try_it']}")
            ti.setWordWrap(True)
            ti.setStyleSheet("font-weight: 700; margin-top: 6px;")
            rl.addWidget(ti)
        self.learn_content_lay.addWidget(rw)

        # Worked Numerical Example + Common Mistakes + Glossary + Rule of Thumb!
        if extra:
            we = extra.get("worked_example")
            if we:
                wc = QFrame()
                wc.setObjectName("Card")
                wl = QVBoxLayout(wc)
                wl.setContentsMargins(18, 14, 18, 14)
                wl.setSpacing(4)
                wt = QLabel(f"📝  Worked Example: {we['title']}")
                wt.setObjectName("SectionTitle")
                wg = QLabel(f"<b>Given:</b>  {we['given']}")
                wg.setWordWrap(True)
                wl.addWidget(wt)
                wl.addWidget(wg)
                for st in we["steps"]:
                    sl = QLabel(clean_rich_text(st))
                    sl.setTextFormat(Qt.TextFormat.RichText)
                    sl.setWordWrap(True)
                    sl.setStyleSheet("font-family: monospace; font-size: 12px; padding-left: 8px;")
                    wl.addWidget(sl)
                wa = QLabel(clean_rich_text(f"✅ Answer:  {we['answer']}"))
                wa.setTextFormat(Qt.TextFormat.RichText)
                wa.setWordWrap(True)
                wa.setStyleSheet(f"color: {self.theme.success}; font-weight: 800; font-size: 13px; margin-top: 6px;")
                wl.addWidget(wa)
                self.learn_content_lay.addWidget(wc)

            # DEEP HANDBOOK FACTS & STANDARDS NUMBERS!
            df = DEEP_FACTS.get(mod["id"])
            if df:
                dfc = QFrame()
                dfc.setObjectName("CardAlt")
                dfl = QVBoxLayout(dfc)
                dfl.setContentsMargins(18, 14, 18, 14)
                dfl.setSpacing(5)
                dft = QLabel(f"📘  {df['title']}")
                dft.setObjectName("SectionTitle")
                dfl.addWidget(dft)
                for fact in df["facts"]:
                    flb = QLabel(clean_rich_text(f"•  {fact}"))
                    flb.setTextFormat(Qt.TextFormat.RichText)
                    flb.setWordWrap(True)
                    flb.setStyleSheet("font-size: 12.5px;")
                    dfl.addWidget(flb)
                mt = df.get("mini_table")
                if mt:
                    mtw = QTableWidget(len(mt["rows"]), len(mt["headers"]))
                    mtw.setHorizontalHeaderLabels(mt["headers"])
                    for r_i, row in enumerate(mt["rows"]):
                        for c_i, val in enumerate(row):
                            mtw.setItem(r_i, c_i, QTableWidgetItem(str(val)))
                    mtw.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
                    mtw.setMinimumHeight(min(220, 42 + 30 * len(mt["rows"])))
                    dfl.addWidget(mtw)
                self.learn_content_lay.addWidget(dfc)

            if extra.get("mistakes"):
                mc = QFrame()
                mc.setObjectName("AlertBanner")
                ml = QVBoxLayout(mc)
                ml.setContentsMargins(18, 12, 18, 12)
                ml.addWidget(QLabel(f"<b style='color:{self.theme.danger}'>⚠️  Common Mistakes &amp; Exam Traps</b>"))
                for ms in extra["mistakes"]:
                    mlb = QLabel(f"  •  {ms}")
                    mlb.setWordWrap(True)
                    ml.addWidget(mlb)
                self.learn_content_lay.addWidget(mc)

            if extra.get("glossary"):
                gc = QFrame()
                gc.setObjectName("Card")
                gl = QVBoxLayout(gc)
                gl.setContentsMargins(18, 12, 18, 12)
                gl.addWidget(QLabel("<b>📖  Key Terms Glossary (Plain English)</b>"))
                for term, defn in extra["glossary"]:
                    glb = QLabel(f"<b>{term}:</b>  {defn}")
                    glb.setWordWrap(True)
                    gl.addWidget(glb)
                if extra.get("rule_of_thumb"):
                    rot = QLabel(f"💡 Golden Rule of Thumb:  {extra['rule_of_thumb']}")
                    rot.setWordWrap(True)
                    rot.setStyleSheet(f"color: {self.theme.warm}; font-weight: 800; margin-top: 6px;")
                    gl.addWidget(rot)
                self.learn_content_lay.addWidget(gc)

        # Research spotlight
        rs = lv.get("research_spotlight")
        if rs:
            rc = QFrame()
            rc.setObjectName("ResearchCard")
            rcl = QVBoxLayout(rc)
            rcl.setContentsMargins(18, 14, 18, 14)
            rh = QLabel(f"🔭  Cool Research Spotlight — {rs['title']}")
            rh.setStyleSheet("font-weight: 800; font-size: 13px;")
            rb = QLabel(rs["summary"])
            rb.setWordWrap(True)
            rcl.addWidget(rh)
            rcl.addWidget(rb)
            self.learn_content_lay.addWidget(rc)

        # BUILD & TEST IT YOURSELF IN SIMULATOR prompt card after EVERY module!
        sim_map = {
            "l1-m1": ("preset_hyd_clamping", "Load the 120 bar Hydraulic Clamp circuit, press Extend, and watch force & chamber pressure climb live!"),
            "l1-m2": ("preset_meter_out", "Change the Meter-Out throttle slider from 20% to 100% and watch flow rate (L/min) & velocity change live!"),
            "l2-m1": ("preset_basic_5_2", "Toggle the port notation button (1–5 vs P,T,A,B) and click Extend/Retract to watch the 5/2 spool flip!"),
            "l2-m3": ("preset_basic_5_2", "Use '+ Add Parts' to drop a Shuttle (OR) and Dual-Pressure (AND) valve, then wire them with the Wire Tool!"),
            "l3-m1": ("preset_meter_out", "Run Meter-Out Speed Control and drag the exhaust throttle slider — watch P_B back-pressure cushion on the oscilloscope!"),
            "l4-m1": ("preset_electro_recip", "Hold START + STOP together with Dominant-OFF checked — confirm K1 stays safely OFF!"),
            "l5-m1": ("preset_basic_5_2", "Click '💥 Test Overlap' to see both pilots push at once and freeze the spool red!"),
            "l5-m2": ("preset_cascade_abba", "Run A+ B+ B− A− Cascade and watch K1/K2 switch cleanly with zero signal overlap!"),
        }
        pid, suggestion = sim_map.get(
            mod["id"],
            ("preset_meter_out", "Open the Simulator Lab, add components from '+ Add Parts', route hoses with the Wire Tool, and test if your circuit works!"),
        )
        sim_cta = QFrame()
        sim_cta.setObjectName("FormulaCard")
        scl = QHBoxLayout(sim_cta)
        scl.setContentsMargins(18, 14, 18, 14)
        sc_txt = QVBoxLayout()
        sc_h = QLabel("🛠️  Build & Test It Yourself in the Simulator!")
        sc_h.setStyleSheet("font-weight: 800; font-size: 14.5px;")
        sc_p = QLabel(suggestion)
        sc_p.setWordWrap(True)
        sc_p.setStyleSheet("font-size: 13.5px;")
        sc_txt.addWidget(sc_h)
        sc_txt.addWidget(sc_p)
        sc_btn = QPushButton("⚡ Try It in Simulator →")
        sc_btn.setObjectName("PrimaryBtn")
        sc_btn.clicked.connect(lambda _c=False, p_id=pid: (self.sim_tab.load_preset(p_id), self._switch_page("sim")))
        scl.addLayout(sc_txt, 1)
        scl.addWidget(sc_btn)
        self.learn_content_lay.addWidget(sim_cta)

        # Personal notes (SQLite saved!)
        nc = QFrame()
        nc.setObjectName("Card")
        nl = QVBoxLayout(nc)
        nl.setContentsMargins(18, 14, 18, 14)
        nh = QLabel("📝  Your Personal Study Notes (Saved Automatically)")
        nh.setObjectName("SectionTitle")
        note_edit = QPlainTextEdit(state["notes"])
        note_edit.setPlaceholderText("Jot down your own shortcut, exam hint, or lab observation...")
        note_edit.setFixedHeight(86)
        save_btn = QPushButton("Save Note")
        save_btn.clicked.connect(lambda: self._save_note(mod["id"], note_edit.toPlainText()))
        nl.addWidget(nh)
        nl.addWidget(note_edit)
        nl.addWidget(save_btn, alignment=Qt.AlignmentFlag.AlignRight)
        self.learn_content_lay.addWidget(nc)
        self.learn_content_lay.addStretch()
        self.learn_scroll.setWidget(self.learn_content_w)

    def _zoom_diagram(self, diagram_key: str, title: str) -> None:
        dlg = QDialog(self)
        dlg.setWindowTitle(f"🔍 {title} — Labeled Engineering Diagram")
        dlg.resize(1060, 460)
        lay = QVBoxLayout(dlg)
        w = ModuleDiagramWidget(diagram_key, self.theme, height_px=380)
        w.setMaximumHeight(900)
        lay.addWidget(w, 1)
        close_b = QPushButton("Close")
        close_b.clicked.connect(dlg.accept)
        lay.addWidget(close_b, alignment=Qt.AlignmentFlag.AlignRight)
        dlg.exec()

    def _mark_learned(self, mod_id: str) -> None:
        awarded = self.store.save_module(mod_id, completed=True)
        self._refresh_xp_widgets()
        self._render_learn_content()
        if awarded:
            QMessageBox.information(self, "Awesome! 🎉", "Module marked learned! +25 XP earned!")

    def _toggle_bookmark(self, mod_id: str) -> None:
        cur = self.store.get_module(mod_id)["bookmarked"]
        self.store.save_module(mod_id, bookmarked=not cur)
        self._render_learn_content()

    def _save_note(self, mod_id: str, text: str) -> None:
        self.store.save_module(mod_id, notes=text)
        QMessageBox.information(self, "Saved ✓", "Your notes are saved locally in SQLite!")

    def _open_online_lookup(self, topic: str) -> None:
        dlg = QDialog(self)
        dlg.setWindowTitle(f"🌐 Free Online Study Boost (No API Key!) — {topic}")
        dlg.resize(700, 520)
        lay = QVBoxLayout(dlg)
        info = QLabel("Fetching live Wikipedia summary, DuckDuckGo facts & OpenAlex research papers (100% free, NO API key needed)...")
        info.setWordWrap(True)
        lay.addWidget(info)
        txt = QPlainTextEdit()
        txt.setReadOnly(True)
        lay.addWidget(txt, 1)

        btn_row = QHBoxLayout()
        g_btn = QPushButton("🔎 Open in Google")
        g_btn.clicked.connect(lambda: open_google_search(f"{topic} fluid power hydraulic pneumatic"))
        gs_btn = QPushButton("🎓 Google Scholar")
        gs_btn.clicked.connect(lambda: open_google_search(f"{topic} hydraulics pneumatics", scholar=True))
        yt_btn = QPushButton("🎬 YouTube Animations")
        yt_btn.clicked.connect(lambda: open_youtube_diagrams(topic))
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(dlg.accept)
        for b in (g_btn, gs_btn, yt_btn):
            btn_row.addWidget(b)
        btn_row.addStretch()
        btn_row.addWidget(close_btn)
        lay.addLayout(btn_row)

        def worker():
            wiki = fetch_wikipedia_summary(topic + " hydraulic pneumatic engineering")
            ddg = fetch_ddg_instant(topic)
            papers = fetch_openalex_papers(topic + " hydraulic pneumatic", limit=3)
            self._online_result.emit("wiki", (dlg, info, txt, wiki, ddg, papers))

        threading.Thread(target=worker, daemon=True).start()
        dlg.exec()

    def _handle_online_result(self, kind: str, payload: Any) -> None:
        if kind == "wiki":
            dlg, info, txt, wiki, ddg, papers = payload
            if not dlg.isVisible():
                return
            chunks: list[str] = []
            if wiki.get("ok"):
                info.setText(f"✅ Loaded live info (NO API key!): {wiki['title']}")
                chunks.append(f"=== WIKIPEDIA SUMMARY: {wiki['title']} ===\n{wiki.get('summary', '')}\nSource: {wiki.get('url', '')}")
            if ddg.get("ok"):
                chunks.append("\n=== DUCKDUCKGO QUICK FACTS ===\n" + (ddg.get("abstract") or "\n• ".join(ddg.get("related", []))))
            if papers:
                chunks.append("\n=== REAL RESEARCH PAPERS (OpenAlex) ===")
                for pp in papers:
                    chunks.append(f"• [{pp['year']}] {pp['title']} ({pp['cites']} citations)\n  {pp['url']}")
            if chunks:
                txt.setPlainText("\n\n".join(chunks))
            else:
                info.setText("⚠️ Offline or unreachable — click 'Open in Google' below or keep studying offline!")
                txt.setPlainText(wiki.get("error", ""))
        elif kind == "grade":
            res: CheckResult = payload
            self._show_check_result(res)
        elif kind == "gen_q":
            self.gen_btn.setEnabled(True)
            self.gen_btn.setText("🌐 Generate 3 Fluid-Power Qs")
            if isinstance(payload, list) and payload:
                for qobj in payload:
                    qid = f"ctx-{random.randint(1000,9999)}"
                    self.store.save_custom_question(
                        qid, qobj["topic"], qobj["question"], qobj["model_answer"], qobj["keywords"]
                    )
                qs = self._all_short_questions()
                self.short_idx = len(qs) - len(payload)
                self._render_short_q()
                QMessageBox.information(
                    self, "3 Context-Aware Q&As Added! 🎉",
                    f"Generated {len(payload)} Fluid Power / Pneumatic / Hydraulic questions and saved them to your local DB!"
                )
            else:
                QMessageBox.warning(self, "Online Q&A", "Could not generate questions right now.")
        elif kind == "ask_ans":
            self.ask_btn.setEnabled(True)
            self.ask_btn.setText("💡 Answer + Diagram!")
            self._render_ask_answer(payload)

    # ---------- PAGE 3: PRACTICE & TYPED ANSWER CHECKER ----------
    def _build_practice_ui(self) -> None:
        root = QVBoxLayout(self.practice_page)
        root.setContentsMargins(18, 14, 18, 14)

        tabs = QTabWidget()
        # Tab A: MCQs
        mcq_host = QWidget()
        mh_lay = QVBoxLayout(mcq_host)
        top = QHBoxLayout()
        self.mcq_score_lbl = QLabel("Score: 0/0")
        self.mcq_score_lbl.setObjectName("BadgeOk")
        top.addWidget(self.mcq_score_lbl)
        top.addStretch()
        for lv in (0, 1, 2, 3, 4, 5):
            b = QPushButton("All" if lv == 0 else f"L{lv}")
            b.clicked.connect(lambda _c=False, l=lv: self._filter_mcqs(l))
            top.addWidget(b)
        shuf = QPushButton("🔀 Shuffle")
        shuf.clicked.connect(self._shuffle_mcqs)
        top.addWidget(shuf)
        mh_lay.addLayout(top)

        self.mcq_list_w = QWidget()
        self.mcq_list_lay = QVBoxLayout(self.mcq_list_w)
        self.mcq_list_lay.setSpacing(12)
        mcq_sa = _scroll_wrap(self.mcq_list_w)
        mcq_sa.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        mh_lay.addWidget(mcq_sa, 1)
        tabs.addTab(mcq_host, "🎯 Quick Quiz (MCQs)")

        # Tab B: Typed Short-Answer Checker (Offline Smart Rubric OR Online AI Tutor!)
        sa_host = QWidget()
        sa_lay = QVBoxLayout(sa_host)
        sa_lay.setContentsMargins(16, 14, 16, 14)
        sa_lay.setSpacing(10)

        sa_top = QHBoxLayout()
        prev_b = QPushButton("← Prev")
        prev_b.clicked.connect(lambda: self._step_short(-1))
        next_b = QPushButton("Next →")
        next_b.clicked.connect(lambda: self._step_short(1))
        self.sa_count_lbl = QLabel("1 / 7")
        self.sa_count_lbl.setObjectName("Badge")
        self.gen_btn = QPushButton("🌐 Generate 3 Fluid-Power Qs")
        self.gen_btn.clicked.connect(self._generate_online_q)
        web_btn = QPushButton("🔎 Search Google")
        web_btn.clicked.connect(lambda: open_google_search(f"{self._all_short_questions()[self.short_idx]['question']}"))
        sa_top.addWidget(prev_b)
        sa_top.addWidget(self.sa_count_lbl)
        sa_top.addWidget(next_b)
        sa_top.addStretch()
        sa_top.addWidget(web_btn)
        sa_top.addWidget(self.gen_btn)
        sa_lay.addLayout(sa_top)

        q_card = QFrame()
        q_card.setObjectName("FormulaCard")
        ql = QVBoxLayout(q_card)
        ql.setContentsMargins(18, 14, 18, 14)
        self.sa_topic_lbl = QLabel("")
        self.sa_topic_lbl.setObjectName("BadgeWarm")
        self.sa_topic_lbl.setMaximumWidth(260)
        self.sa_q_lbl = QLabel("")
        self.sa_q_lbl.setWordWrap(True)
        self.sa_q_lbl.setStyleSheet("font-size: 16px; font-weight: 800; margin-top: 4px;")
        ql.addWidget(self.sa_topic_lbl)
        ql.addWidget(self.sa_q_lbl)
        sa_lay.addWidget(q_card)

        self.sa_input = QPlainTextEdit()
        self.sa_input.setPlaceholderText("Type your explanation here in plain English (no need to sound like a textbook!)...")
        self.sa_input.setMinimumHeight(90)
        self.sa_input.setMaximumHeight(125)
        sa_lay.addWidget(self.sa_input)

        chk_row = QHBoxLayout()
        b_off = QPushButton("🧠 Check My Answer (Offline Smart)")
        b_off.setObjectName("PrimaryBtn")
        b_off.clicked.connect(self._check_typed_offline)
        b_on = QPushButton("🌐 Check with Online AI Tutor")
        b_on.setObjectName("WarmBtn")
        b_on.clicked.connect(self._check_typed_online)
        b_show = QPushButton("👀 Show Model Answer")
        b_show.clicked.connect(self._reveal_model_answer)
        chk_row.addWidget(b_off)
        chk_row.addWidget(b_on)
        chk_row.addWidget(b_show)
        chk_row.addStretch()
        sa_lay.addLayout(chk_row)

        self.sa_feedback_card = QFrame()
        self.sa_feedback_card.setObjectName("Card")
        fl = QVBoxLayout(self.sa_feedback_card)
        fl.setContentsMargins(16, 12, 16, 12)
        self.sa_fb_title = QLabel("")
        self.sa_fb_title.setStyleSheet("font-size: 15px; font-weight: 800;")
        self.sa_fb_body = QLabel("")
        self.sa_fb_body.setWordWrap(True)
        self.sa_fb_model = QLabel("")
        self.sa_fb_model.setWordWrap(True)
        self.sa_fb_model.setStyleSheet("margin-top: 6px; padding: 8px; border-radius: 8px; font-size: 12px;")
        fl.addWidget(self.sa_fb_title)
        fl.addWidget(self.sa_fb_body)
        fl.addWidget(self.sa_fb_model)
        self.sa_feedback_card.setVisible(False)
        sa_lay.addWidget(self.sa_feedback_card)
        sa_lay.addStretch()

        tabs.addTab(_scroll_wrap(sa_host), "✍️ Typed Answer Checker (Offline + Online)")
        # Tab C: ASK ANY QUESTION -> Long Point-Wise Answer + Auto-Matched Diagram!
        ask_host = QWidget()
        ask_lay = QVBoxLayout(ask_host)
        ask_lay.setContentsMargins(16, 14, 16, 14)
        ask_lay.setSpacing(10)

        ask_hdr = QLabel("<b>💬  Ask Any Fluid Power Question → Long Point-Wise Answer + Matching Diagram!</b>")
        ask_hdr.setStyleSheet("font-size: 14px;")
        ask_lay.addWidget(ask_hdr)

        in_row = QHBoxLayout()
        self.ask_input = QLineEdit()
        self.ask_input.setPlaceholderText("Ask e.g.: How does air move in a 5/2 valve?  or  Explain tandem cylinder vs double acting...")
        self.ask_input.returnPressed.connect(self._run_ask_question)
        self.ask_btn = QPushButton("💡 Answer + Diagram!")
        self.ask_btn.setObjectName("PrimaryBtn")
        self.ask_btn.clicked.connect(self._run_ask_question)
        in_row.addWidget(self.ask_input, 1)
        in_row.addWidget(self.ask_btn)
        ask_lay.addLayout(in_row)

        self.ask_result_w = QWidget()
        self.ask_result_lay = QVBoxLayout(self.ask_result_w)
        self.ask_result_lay.setSpacing(10)
        ask_lay.addWidget(_scroll_wrap(self.ask_result_w), 1)
        tabs.addTab(ask_host, "💬 Ask Any Question (+ Diagram)")

        # Tab D: Extra Solved Worked Examples Bank!
        ex_host = QWidget()
        ex_lay = QVBoxLayout(ex_host)
        ex_lay.setContentsMargins(16, 14, 16, 14)
        ex_lay.setSpacing(12)
        ex_lay.addWidget(QLabel("<b>📝  Extra Step-by-Step Worked Numericals (Levels 1–5)</b>"))
        for ex in EXTRA_WORKED_EXAMPLES:
            ec = QFrame()
            ec.setObjectName("Card")
            el = QVBoxLayout(ec)
            el.setContentsMargins(16, 12, 16, 12)
            el.setSpacing(4)
            eh = QLabel(f"Level {ex['level']}  •  {ex['title']}")
            eh.setObjectName("Badge")
            el.addWidget(eh)
            eg = QLabel(clean_rich_text(f"<b>Given:</b>  {ex['given']}"))
            eg.setTextFormat(Qt.TextFormat.RichText); eg.setWordWrap(True); el.addWidget(eg)
            for st in ex["steps"]:
                sl = QLabel(clean_rich_text(st))
                sl.setTextFormat(Qt.TextFormat.RichText); sl.setWordWrap(True)
                sl.setStyleSheet("padding-left: 10px; font-size: 12.5px;")
                el.addWidget(sl)
            ea = QLabel(clean_rich_text(f"✅  {ex['answer']}"))
            ea.setTextFormat(Qt.TextFormat.RichText); ea.setWordWrap(True)
            ea.setStyleSheet(f"color:{self.theme.success}; font-weight:800; margin-top:4px;")
            el.addWidget(ea)
            ex_lay.addWidget(ec)
        ex_lay.addStretch()
        tabs.addTab(_scroll_wrap(ex_host), f"📝 Worked Examples ({len(EXTRA_WORKED_EXAMPLES)})")

        root.addWidget(tabs)

    def _filter_mcqs(self, lv: int) -> None:
        self.mcq_filter = lv
        self._render_mcqs()

    def _shuffle_mcqs(self) -> None:
        random.shuffle(self.mcq_order)
        self._render_mcqs()

    def _render_mcqs(self) -> None:
        _clear_layout(self.mcq_list_lay)
        r_c, tot_c = self.store.mcq_stats()
        self.mcq_score_lbl.setText(f"🏆 Solved: {r_c} / {tot_c} attempted  (+15 XP each)")
        prev_map = self.store.get_mcq_map()
        items = self.mcq_order if self.mcq_filter == 0 else [q for q in self.mcq_order if q["level"] == self.mcq_filter]
        for idx, q in enumerate(items, 1):
            card = QFrame()
            card.setObjectName("Card")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(16, 12, 16, 12)
            cl.setSpacing(8)
            hdr = QLabel(f"Q{idx} • Level {q['level']}  |  {', '.join(q.get('standards', []))}")
            hdr.setObjectName("Badge")
            hdr.setMaximumWidth(280)
            qt = QLabel(q["question"])
            qt.setWordWrap(True)
            qt.setStyleSheet("font-size: 13px; font-weight: 700;")
            cl.addWidget(hdr)
            cl.addWidget(qt)

            attempt = prev_map.get(q["id"])
            opts_lay = QVBoxLayout()
            opts_lay.setSpacing(6)
            for oi, opt in enumerate(q["options"]):
                safe_opt = opt.replace("&", "&&")
                btn = QPushButton(f"{chr(65+oi)}.  {safe_opt}")
                btn.setStyleSheet("text-align: left; padding: 8px 12px;")
                if attempt is not None:
                    if oi == q["correct_index"]:
                        btn.setStyleSheet(f"text-align: left; padding: 8px 12px; background:{self.theme.success_soft}; border:2px solid {self.theme.success}; color:{self.theme.success}; font-weight:700;")
                    elif oi == attempt["selected_index"]:
                        btn.setStyleSheet(f"text-align: left; padding: 8px 12px; background:{self.theme.danger_soft}; border:2px solid {self.theme.danger}; color:{self.theme.danger}; font-weight:700;")
                btn.clicked.connect(lambda _c=False, qq=q, chosen=oi: self._answer_mcq(qq, chosen))
                opts_lay.addWidget(btn)
            cl.addLayout(opts_lay)

            if attempt is not None:
                ok = attempt["correct"]
                exp = QLabel(("✅ Spot on! " if ok else "💡 Good try! ") + q["explanation"])
                exp.setWordWrap(True)
                exp.setStyleSheet(f"color:{self.theme.success if ok else self.theme.text_muted}; font-size:12px;")
                cl.addWidget(exp)

            self.mcq_list_lay.addWidget(card)
        self.mcq_list_lay.addStretch()

    def _answer_mcq(self, q: dict[str, Any], chosen: int) -> None:
        self.store.record_mcq(q["id"], q["level"], chosen == q["correct_index"], chosen)
        self._refresh_xp_widgets()
        self._render_mcqs()

    def _step_short(self, delta: int) -> None:
        qs = self._all_short_questions()
        self.short_idx = (self.short_idx + delta) % len(qs)
        self.sa_input.clear()
        self.sa_feedback_card.setVisible(False)
        self._render_short_q()

    def _render_short_q(self) -> None:
        qs = self._all_short_questions()
        if not qs:
            return
        self.short_idx = min(self.short_idx, len(qs) - 1)
        q = qs[self.short_idx]
        self.sa_count_lbl.setText(f"{self.short_idx + 1} / {len(qs)}")
        self.sa_topic_lbl.setText(f"Level {q.get('level', 1)} • {q['topic']}")
        self.sa_q_lbl.setText(q["question"])

    def _check_typed_offline(self) -> None:
        q = self._all_short_questions()[self.short_idx]
        res = check_answer_offline(self.sa_input.toPlainText(), q["model_answer"], q.get("keywords", []))
        self.store.record_typed_attempt(q["id"], self.sa_input.toPlainText(), res.score_pct, res.mode, res.feedback)
        self._refresh_xp_widgets()
        self._show_check_result(res)

    def _check_typed_online(self) -> None:
        q = self._all_short_questions()[self.short_idx]
        provider = self.store.get_setting("ai_provider", "gemini")
        api_key = self.store.get_setting("ai_key", "")
        endpoint = self.store.get_setting("ai_endpoint", "")
        model = self.store.get_setting("ai_model", "")
        self.sa_feedback_card.setVisible(True)
        self.sa_fb_title.setText("⏳ Checking with Online AI Tutor...")
        self.sa_fb_body.setText("If offline or no key is set, I'll automatically fall back to Offline Smart Check!")
        self.sa_fb_model.setText("")

        def worker():
            res = check_answer_online(
                provider=provider, api_key=api_key, endpoint=endpoint, model=model,
                question=q["question"], user_answer=self.sa_input.toPlainText(),
                model_answer=q["model_answer"], keywords=q.get("keywords", []),
            )
            self._online_result.emit("grade", res)

        threading.Thread(target=worker, daemon=True).start()

    def _show_check_result(self, res: CheckResult) -> None:
        q = self._all_short_questions()[self.short_idx]
        self.store.record_typed_attempt(q["id"], self.sa_input.toPlainText(), res.score_pct, res.mode, res.feedback)
        self._refresh_xp_widgets()
        color = self.theme.success if res.score_pct >= 75 else (self.theme.warm if res.score_pct >= 50 else self.theme.danger)
        self.sa_feedback_card.setVisible(True)
        self.sa_fb_title.setText(f"{res.score_pct}%  —  {res.verdict}  [{res.mode}]")
        self.sa_fb_title.setStyleSheet(f"font-size: 15px; font-weight: 800; color: {color};")
        self.sa_fb_body.setText(res.feedback)
        self.sa_fb_model.setText(f"✅ Model Answer:\n{res.model_answer}")
        self.sa_fb_model.setStyleSheet(f"background:{self.theme.bg_card_alt}; padding:10px; border-radius:8px; font-size:12px;")
        self.sa_fb_model.setMinimumHeight(68)
        self.sa_feedback_card.adjustSize()

    def _reveal_model_answer(self) -> None:
        q = self._all_short_questions()[self.short_idx]
        self.sa_feedback_card.setVisible(True)
        self.sa_fb_title.setText("📖 Reference Model Answer")
        self.sa_fb_title.setStyleSheet(f"font-size: 14px; font-weight: 800; color: {self.theme.accent};")
        self.sa_fb_body.setText(f"Key concepts: {', '.join(k.split('|')[0] for k in q.get('keywords', []))}")
        self.sa_fb_model.setText(q["model_answer"])

    def _run_ask_question(self) -> None:
        q = self.ask_input.text().strip()
        if not q:
            return
        self.ask_btn.setEnabled(False)
        self.ask_btn.setText("⏳ Thinking...")

        def worker():
            ans = answer_any_question(q)
            self._online_result.emit("ask_ans", ans)

        threading.Thread(target=worker, daemon=True).start()

    def _render_ask_answer(self, ans: dict[str, Any]) -> None:
        _clear_layout(self.ask_result_lay)
        hdr = QLabel(f"📘  {ans['title']}")
        hdr.setObjectName("SectionTitle")
        self.ask_result_lay.addWidget(hdr)

        src_row = QHBoxLayout()
        src = QLabel(f"Source: {ans['source_note']}")
        src.setObjectName("BadgeOk")
        g_open = QPushButton("🔎 Open Full Answer on Google")
        g_open.clicked.connect(lambda _c=False, qq=ans.get("query", ans["title"]): open_google_search(qq))
        src_row.addWidget(src)
        src_row.addStretch()
        src_row.addWidget(g_open)
        self.ask_result_lay.addLayout(src_row)

        # Matching labeled diagram!
        self.ask_result_lay.addWidget(ModuleDiagramWidget(ans["diagram_key"], self.theme, height_px=270))

        # Structured point-wise breakdown card
        pc = QFrame()
        pc.setObjectName("Card")
        pl = QVBoxLayout(pc)
        pl.setContentsMargins(18, 14, 18, 14)
        pl.setSpacing(6)
        pl.addWidget(QLabel("<b>Point-Wise Explanation:</b>"))
        for idx, pt in enumerate(ans["points"], 1):
            lb = QLabel(clean_rich_text(f"<b>{idx}.</b>  {pt}"))
            lb.setTextFormat(Qt.TextFormat.RichText)
            lb.setWordWrap(True)
            lb.setStyleSheet("font-size: 13px;")
            pl.addWidget(lb)
        if ans.get("live_extra"):
            ex_l = QLabel(clean_rich_text(f"<b>🌐 Additional Live Web Context:</b>  {ans['live_extra'][:650]}"))
            ex_l.setTextFormat(Qt.TextFormat.RichText)
            ex_l.setWordWrap(True)
            ex_l.setStyleSheet(f"margin-top:8px; padding:10px; background:{self.theme.accent_soft}; border-radius:8px; font-size:12px;")
            pl.addWidget(ex_l)
        self.ask_result_lay.addWidget(pc)
        self.ask_result_lay.addStretch()

    def _build_atlas_ui(self) -> None:
        lay = QVBoxLayout(self.atlas_page)
        lay.setContentsMargins(24, 18, 24, 28)
        lay.setSpacing(14)

        t = QLabel("🧭  Complete Cylinders & DCVs Airflow Atlas (From Your PDFs!)")
        t.setObjectName("Title")
        sub = QLabel("Every single cylinder & directional control valve from UNIT-1 & UNIT-2 — with cutaway diagrams showing EXACTLY how air/oil moves!")
        sub.setObjectName("Muted")
        sub.setWordWrap(True)
        lay.addWidget(t)
        lay.addWidget(sub)

        for entry in ATLAS_ENTRIES:
            card = QFrame()
            card.setObjectName("Card")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(18, 14, 18, 14)
            cl.setSpacing(8)
            hr = QHBoxLayout()
            kb = QLabel(f"{entry['kind']}  •  {entry['pdf_ref']}")
            kb.setObjectName("BadgeWarm" if entry["kind"] == "DCV" else "Badge")
            nt = QLabel(entry["name"])
            nt.setObjectName("SectionTitle")
            hr.addWidget(kb)
            hr.addWidget(nt)
            hr.addStretch()
            cl.addLayout(hr)

            cl.addWidget(AtlasDiagramWidget(entry["id"]))

            flow_row = QHBoxLayout()
            f_in = QFrame()
            f_in.setStyleSheet(f"background:{self.theme.danger_soft}; border:1px solid {self.theme.danger}; border-radius:8px;")
            fil = QVBoxLayout(f_in); fil.setContentsMargins(10, 7, 10, 7)
            lbl_in = QLabel(clean_rich_text(f"<b>🔴 Supply / Extend Path:</b>  {entry['air_in']}"))
            lbl_in.setTextFormat(Qt.TextFormat.RichText); lbl_in.setWordWrap(True)
            lbl_in.setStyleSheet("font-size:12px; border:none; background:transparent;")
            fil.addWidget(lbl_in)

            f_out = QFrame()
            f_out.setStyleSheet(f"background:{self.theme.accent_soft}; border:1px solid {self.theme.accent}; border-radius:8px;")
            fol = QVBoxLayout(f_out); fol.setContentsMargins(10, 7, 10, 7)
            lbl_out = QLabel(clean_rich_text(f"<b>🔵 Return / Retract Path:</b>  {entry['air_out']}"))
            lbl_out.setTextFormat(Qt.TextFormat.RichText); lbl_out.setWordWrap(True)
            lbl_out.setStyleSheet("font-size:12px; border:none; background:transparent;")
            fol.addWidget(lbl_out)

            flow_row.addWidget(f_in, 1)
            flow_row.addWidget(f_out, 1)
            cl.addLayout(flow_row)

            for pt in entry["points"]:
                plb = QLabel(clean_rich_text(f"  •  {pt}"))
                plb.setTextFormat(Qt.TextFormat.RichText); plb.setWordWrap(True)
                plb.setStyleSheet("font-size: 12.5px;")
                cl.addWidget(plb)
            lay.addWidget(card)
        lay.addStretch()

    def _generate_online_q(self) -> None:
        from PyQt6.QtWidgets import QInputDialog
        topic, ok = QInputDialog.getText(
            self,
            "🌐 Generate 3 Context-Aware Fluid-Power Questions",
            "Enter any pneumatic / hydraulic / PLC topic:\n(e.g., tandem cylinder, 5/2 DCV, meter-out, accumulator, cavitation)",
            text="tandem cylinder",
        )
        if not ok or not topic.strip():
            return
        self.gen_btn.setEnabled(False)
        self.gen_btn.setText("⏳ Generating 3 Qs...")

        def worker():
            res = generate_context_questions(topic.strip())
            self._online_result.emit("gen_q", res)

        threading.Thread(target=worker, daemon=True).start()

    # ---------- PAGE 4: CALCULATORS ----------
    def _build_calc_ui(self) -> None:
        lay = QVBoxLayout(self.calc_page)
        lay.setContentsMargins(26, 22, 26, 28)
        lay.setSpacing(16)

        t = QLabel("🧮  Quick Visual Engineering Calculators")
        t.setObjectName("Title")
        lay.addWidget(t)

        grid = QGridLayout()
        grid.setSpacing(14)

        # 1. Pascal's Law
        pc = QFrame()
        pc.setObjectName("Card")
        pl = QVBoxLayout(pc)
        pl.setContentsMargins(16, 14, 16, 14)
        pl.addWidget(QLabel("<b>💪 Pascal's Law — Cylinder Force</b>"))
        p_bar = QDoubleSpinBox(); p_bar.setRange(1, 500); p_bar.setValue(100); p_bar.setSuffix(" bar")
        p_bore = QDoubleSpinBox(); p_bore.setRange(10, 400); p_bore.setValue(80); p_bore.setSuffix(" mm bore")
        p_rod = QDoubleSpinBox(); p_rod.setRange(4, 250); p_rod.setValue(36); p_rod.setSuffix(" mm rod")
        p_out = QLabel("")
        p_out.setStyleSheet("font-size: 16px; font-weight: 800;")
        def upd_pascal():
            import math
            ac = math.pi * (p_bore.value() * 1e-3) ** 2 / 4
            aa = max(0.0, math.pi * ((p_bore.value() * 1e-3) ** 2 - (p_rod.value() * 1e-3) ** 2) / 4)
            p_out.setText(f"Extend: {p_bar.value()*1e5*ac/1000:.2f} kN  |  Retract: {p_bar.value()*1e5*aa/1000:.2f} kN")
        for w in (p_bar, p_bore, p_rod):
            w.valueChanged.connect(upd_pascal); pl.addWidget(w)
        pl.addWidget(p_out); upd_pascal()
        grid.addWidget(pc, 0, 0)

        # 2. Continuity Q = Av
        cc = QFrame()
        cc.setObjectName("Card")
        cl = QVBoxLayout(cc)
        cl.setContentsMargins(16, 14, 16, 14)
        cl.addWidget(QLabel("<b>🌊 Continuity — Pipe Velocity (Q = Av)</b>"))
        c_q = QDoubleSpinBox(); c_q.setRange(1, 500); c_q.setValue(30); c_q.setSuffix(" L/min")
        c_d = QDoubleSpinBox(); c_d.setRange(2, 120); c_d.setValue(12); c_d.setSuffix(" mm ID")
        c_out = QLabel("")
        c_out.setStyleSheet("font-size: 16px; font-weight: 800;")
        def upd_cont():
            import math
            v = (c_q.value() / 60000.0) / (math.pi * (c_d.value() * 1e-3) ** 2 / 4)
            tag = "✅ Great!" if v <= 6.0 else "⚠️ Too fast (loss/heat!)"
            c_out.setText(f"v = {v:.2f} m/s   {tag}")
        c_q.valueChanged.connect(upd_cont); c_d.valueChanged.connect(upd_cont)
        cl.addWidget(c_q); cl.addWidget(c_d); cl.addWidget(c_out); upd_cont()
        grid.addWidget(cc, 0, 1)

        # 3. Reynolds & ISO VG
        rc = QFrame()
        rc.setObjectName("Card")
        rl = QVBoxLayout(rc)
        rl.setContentsMargins(16, 14, 16, 14)
        rl.addWidget(QLabel("<b>🍯 Reynolds Number &amp; ISO VG Grade</b>"))
        r_vg = QComboBox()
        for g in (22, 32, 46, 68, 100):
            r_vg.addItem(f"ISO VG {g} ({g} cSt @ 40°C)", g)
        r_vg.setCurrentIndex(2)
        r_v = QDoubleSpinBox(); r_v.setRange(0.1, 20); r_v.setValue(3.2); r_v.setSuffix(" m/s")
        r_d = QDoubleSpinBox(); r_d.setRange(2, 100); r_d.setValue(16); r_d.setSuffix(" mm ID")
        r_bar = QProgressBar(); r_bar.setRange(0, 6000); r_bar.setTextVisible(False)
        r_out = QLabel("")
        r_out.setStyleSheet("font-size: 15px; font-weight: 800;")
        def upd_re():
            nu = float(r_vg.currentData()) * 1e-6
            re = (r_v.value() * r_d.value() * 1e-3) / nu
            reg = "Laminar (Smooth)" if re < 2000 else ("Transitional" if re <= 4000 else "Turbulent (Lossy)")
            r_bar.setValue(min(6000, int(re)))
            r_out.setText(f"Re = {int(re)}  —  {reg}")
        r_vg.currentIndexChanged.connect(upd_re); r_v.valueChanged.connect(upd_re); r_d.valueChanged.connect(upd_re)
        rl.addWidget(r_vg); rl.addWidget(r_v); rl.addWidget(r_d); rl.addWidget(r_bar); rl.addWidget(r_out); upd_re()
        grid.addWidget(rc, 1, 0)

        # 4. Accumulator Sizing
        ac = QFrame()
        ac.setObjectName("Card")
        al = QVBoxLayout(ac)
        al.setContentsMargins(16, 14, 16, 14)
        al.addWidget(QLabel("<b>🔋 Accumulator Sizing (N₂ Gas Law)</b>"))
        a_dv = QDoubleSpinBox(); a_dv.setRange(0.1, 50); a_dv.setValue(2.0); a_dv.setSuffix(" L usable ΔV")
        a_p1 = QDoubleSpinBox(); a_p1.setRange(10, 300); a_p1.setValue(80); a_p1.setSuffix(" bar p₁ min")
        a_p2 = QDoubleSpinBox(); a_p2.setRange(20, 400); a_p2.setValue(140); a_p2.setSuffix(" bar p₂ max")
        a_n = QComboBox(); a_n.addItem("Adiabatic (fast, n = 1.4)", 1.4); a_n.addItem("Isothermal (slow, n = 1.0)", 1.0)
        a_out = QLabel("")
        a_out.setStyleSheet("font-size: 16px; font-weight: 800;")
        def upd_acc():
            dv, p1, p2, n = a_dv.value(), a_p1.value(), a_p2.value(), float(a_n.currentData())
            if p2 <= p1:
                a_out.setText("⚠️ p₂ must be > p₁!")
                return
            p0 = 0.9 * p1
            v0 = (dv * (p1 / p0) ** (1.0 / n)) / (1.0 - (p1 / p2) ** (1.0 / n))
            a_out.setText(f"Pre-charge p₀ = {p0:.1f} bar   |   V₀ = {v0:.2f} L")
        for w in (a_dv, a_p1, a_p2):
            w.valueChanged.connect(upd_acc); al.addWidget(w)
        a_n.currentIndexChanged.connect(upd_acc); al.addWidget(a_n); al.addWidget(a_out); upd_acc()
        grid.addWidget(ac, 1, 1)

        lay.addLayout(grid)
        lay.addStretch()

    # ---------- PAGE 5: HANDS-ON LABS ----------
    def _build_labs_ui(self) -> None:
        lay = QVBoxLayout(self.labs_page)
        lay.setContentsMargins(26, 22, 26, 28)
        lay.setSpacing(14)

        t = QLabel("🧪  Hands-On Labs (Pluggable JSON Manifests)")
        t.setObjectName("Title")
        sub = QLabel("Drop any new lab JSON file into data/labs/ (matching lab_schema.json) and it pops up right here!")
        sub.setObjectName("Muted")
        lay.addWidget(t)
        lay.addWidget(sub)

        for lab in self.labs:
            card = QFrame()
            card.setObjectName("Card")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(18, 16, 18, 16)
            hdr = QLabel(f"Level {lab['level']}  •  {lab.get('domain', 'fluid')}  •  ~{lab.get('estimated_minutes', 20)} min")
            hdr.setObjectName("Badge")
            hdr.setMaximumWidth(300)
            lt = QLabel(lab["title"])
            lt.setStyleSheet("font-size: 16px; font-weight: 800;")
            cl.addWidget(hdr)
            cl.addWidget(lt)
            for obj in lab.get("objectives", []):
                o = QLabel(f"  ✓  {obj}")
                o.setWordWrap(True)
                cl.addWidget(o)
            go = QPushButton("⚡ Launch Starter Circuit in Simulator")
            go.setObjectName("PrimaryBtn")
            go.clicked.connect(lambda _c=False, pid=lab["starter_circuit"]: (self.sim_tab.load_preset(pid), self._switch_page("sim")))
            cl.addWidget(go, alignment=Qt.AlignmentFlag.AlignRight)
            lay.addWidget(card)
        lay.addStretch()

    # ---------- PAGE 6: ONLINE & THEMES ----------
    def _build_settings_ui(self) -> None:
        lay = QVBoxLayout(self.settings_page)
        lay.setContentsMargins(26, 22, 26, 28)
        lay.setSpacing(16)

        t = QLabel("🎨  Themes, Progress & Optional Online Boost")
        t.setObjectName("Title")
        lay.addWidget(t)

        # Theme picker
        tc = QFrame()
        tc.setObjectName("Card")
        tl = QVBoxLayout(tc)
        tl.setContentsMargins(18, 16, 18, 16)
        tl.addWidget(QLabel("<b>Pick a Vibe You Actually Like Studying In!</b>"))
        tgrid = QGridLayout()
        for i, th in enumerate(THEMES.values()):
            b = QPushButton(f"{th.emoji}  {th.name}\n{th.tagline[:38]}")
            b.setMinimumHeight(56)
            b.clicked.connect(lambda _c=False, k=th.key: self.apply_theme(k))
            tgrid.addWidget(b, i // 2, i % 2)
        tl.addLayout(tgrid)
        lay.addWidget(tc)

        # Online Boost settings
        oc = QFrame()
        oc.setObjectName("Card")
        ol = QVBoxLayout(oc)
        ol.setContentsMargins(18, 16, 18, 16)
        ol.setSpacing(8)
        ol.addWidget(QLabel("<b>🌐 Optional Online Features (Keep App 100% Offline Until You Want More!)</b>"))
        on_chk = QCheckBox("Enable Online Boost (Wikipedia deep-dive always works free without any key!)")
        on_chk.setChecked(self._is_online_enabled())
        on_chk.toggled.connect(lambda checked: (self.store.set_setting("online_enabled", "1" if checked else "0"), self._update_online_pill()))
        ol.addWidget(on_chk)

        prov = QComboBox()
        prov.addItem("Google Gemini API", "gemini")
        prov.addItem("OpenAI / Compatible API", "openai")
        prov.addItem("Local Ollama (Free, no key!)", "ollama")
        cur_p = self.store.get_setting("ai_provider", "gemini")
        idx = prov.findData(cur_p)
        if idx >= 0:
            prov.setCurrentIndex(idx)
        key_in = QLineEdit(self.store.get_setting("ai_key", ""))
        key_in.setEchoMode(QLineEdit.EchoMode.Password)
        key_in.setPlaceholderText("Optional API key for AI typed-answer tutoring & question generation")
        ep_in = QLineEdit(self.store.get_setting("ai_endpoint", ""))
        ep_in.setPlaceholderText("Optional custom endpoint (e.g., http://localhost:11434 for Ollama)")
        mod_in = QLineEdit(self.store.get_setting("ai_model", ""))
        mod_in.setPlaceholderText("Optional model (default: gemini-2.0-flash / gpt-4o-mini / llama3.2)")

        save_ai = QPushButton("Save Online Settings")
        save_ai.setObjectName("PrimaryBtn")
        def do_save_ai():
            self.store.set_setting("ai_provider", prov.currentData())
            self.store.set_setting("ai_key", key_in.text().strip())
            self.store.set_setting("ai_endpoint", ep_in.text().strip())
            self.store.set_setting("ai_model", mod_in.text().strip())
            QMessageBox.information(self, "Saved ✓", "Online Tutor settings saved locally.")
        save_ai.clicked.connect(do_save_ai)

        ol.addWidget(QLabel("AI Tutor Provider (optional):"))
        ol.addWidget(prov)
        ol.addWidget(key_in)
        ol.addWidget(ep_in)
        ol.addWidget(mod_in)
        ol.addWidget(save_ai, alignment=Qt.AlignmentFlag.AlignRight)
        lay.addWidget(oc)

        # Progress management
        pc = QFrame()
        pc.setObjectName("Card")
        pl = QHBoxLayout(pc)
        pl.setContentsMargins(18, 14, 18, 14)
        pl.addWidget(QLabel(f"<b>💾 Local Progress DB:</b>  {self.store.path}"))
        pl.addStretch()
        exp_b = QPushButton("Export JSON")
        exp_b.clicked.connect(self._export_progress)
        rst_b = QPushButton("Reset Progress")
        rst_b.setObjectName("DangerBtn")
        rst_b.clicked.connect(self._reset_progress)
        pl.addWidget(exp_b)
        pl.addWidget(rst_b)
        lay.addWidget(pc)
        lay.addStretch()

    def _export_progress(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Export Progress JSON", "fluidlab_progress.json", "JSON (*.json)")
        if not path:
            return
        Path(path).write_text(json.dumps(self.store.export_progress(), indent=2), encoding="utf-8")
        QMessageBox.information(self, "Exported ✓", f"Saved progress to {path}")

    def _reset_progress(self) -> None:
        reply = QMessageBox.question(self, "Reset Progress?", "Clear all XP, completed modules, notes & MCQ history?")
        if reply == QMessageBox.StandardButton.Yes:
            self.store.reset_progress()
            self._refresh_xp_widgets()
            self._render_home()
