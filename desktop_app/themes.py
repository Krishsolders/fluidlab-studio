"""
Cheerful, readable engineering-lab themes inspired by Brilliant.org, Duolingo,
and Notion daylight workspaces — zero depressing gloomy darkness!
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Theme:
    key: str
    name: str
    emoji: str
    tagline: str
    bg_app: str
    bg_sidebar: str
    bg_card: str
    bg_card_alt: str
    bg_input: str
    border: str
    border_strong: str
    text: str
    text_muted: str
    accent: str        # Hydraulic blue / primary action
    accent_hover: str
    accent_soft: str
    warm: str          # Pneumatic amber / XP / streaks
    warm_soft: str
    success: str       # Emerald win / mastered
    success_soft: str
    danger: str        # Coral warning / conflict
    danger_soft: str
    purple: str        # Fun badge / research spotlight
    purple_soft: str
    canvas_bg: str
    canvas_grid: str
    sym_stroke: str
    sym_fill: str


THEMES: dict[str, Theme] = {
    "solar_lab": Theme(
        key="solar_lab",
        name="Solar Lab",
        emoji="☀️",
        tagline="Warm, bright daylight studio — cheerful & easy on the eyes",
        bg_app="#FBF8F3",
        bg_sidebar="#FFFFFF",
        bg_card="#FFFFFF",
        bg_card_alt="#F3EFE8",
        bg_input="#F9F6F0",
        border="#E4DDD0",
        border_strong="#CFC4B0",
        text="#1F2937",
        text_muted="#5B6779",
        accent="#0284C7",
        accent_hover="#0369A1",
        accent_soft="#E0F2FE",
        warm="#D97706",
        warm_soft="#FEF3C7",
        success="#059669",
        success_soft="#D1FAE5",
        danger="#E11D48",
        danger_soft="#FFE4E6",
        purple="#7C3AED",
        purple_soft="#EDE9FE",
        canvas_bg="#FFFDF9",
        canvas_grid="#E8E1D3",
        sym_stroke="#1E293B",
        sym_fill="#FFFFFF",
    ),
    "studio_mint": Theme(
        key="studio_mint",
        name="Studio Mint",
        emoji="🌿",
        tagline="Fresh mint-white engineering notebook — calm & energizing",
        bg_app="#F1FAF6",
        bg_sidebar="#FFFFFF",
        bg_card="#FFFFFF",
        bg_card_alt="#E3F5ED",
        bg_input="#F5FCF9",
        border="#CBE8DA",
        border_strong="#A2D6BD",
        text="#13302A",
        text_muted="#4B6E66",
        accent="#0D9488",
        accent_hover="#0F766E",
        accent_soft="#CCFBF1",
        warm="#EA580C",
        warm_soft="#FFEDD5",
        success="#16A34A",
        success_soft="#DCFCE7",
        danger="#E11D48",
        danger_soft="#FFE4E6",
        purple="#6366F1",
        purple_soft="#E0E7FF",
        canvas_bg="#FAFEFC",
        canvas_grid="#D2EAE0",
        sym_stroke="#13302A",
        sym_fill="#FFFFFF",
    ),
    "blueprint": Theme(
        key="blueprint",
        name="Drafting Table",
        emoji="📐",
        tagline="Crisp sky-blue CAD blueprint — classic & razor sharp",
        bg_app="#EFF6FF",
        bg_sidebar="#FFFFFF",
        bg_card="#FFFFFF",
        bg_card_alt="#E0EEFF",
        bg_input="#F5F9FF",
        border="#C5DCFA",
        border_strong="#93C5FD",
        text="#172554",
        text_muted="#475D8A",
        accent="#2563EB",
        accent_hover="#1D4ED8",
        accent_soft="#DBEAFE",
        warm="#D97706",
        warm_soft="#FEF3C7",
        success="#059669",
        success_soft="#D1FAE5",
        danger="#DC2626",
        danger_soft="#FEE2E2",
        purple="#7C3AED",
        purple_soft="#EDE9FE",
        canvas_bg="#F8FBFF",
        canvas_grid="#D4E5FC",
        sym_stroke="#1E3A8A",
        sym_fill="#FFFFFF",
    ),
    "cozy_dusk": Theme(
        key="cozy_dusk",
        name="Cozy Dusk",
        emoji="🌇",
        tagline="Soft warm twilight indigo for late-night study (never harsh black!)",
        bg_app="#232946",
        bg_sidebar="#1B2038",
        bg_card="#2E3556",
        bg_card_alt="#373F66",
        bg_input="#262C49",
        border="#434C78",
        border_strong="#596499",
        text="#F4F1EA",
        text_muted="#B8C1EC",
        accent="#60A5FA",
        accent_hover="#93C5FD",
        accent_soft="#283E6B",
        warm="#FBBF24",
        warm_soft="#4D3D1A",
        success="#34D399",
        success_soft="#1B4339",
        danger="#FB7185",
        danger_soft="#4E2332",
        purple="#C4B5FD",
        purple_soft="#3A3163",
        canvas_bg="#1F2540",
        canvas_grid="#363E64",
        sym_stroke="#F4F1EA",
        sym_fill="#2B3252",
    ),
}

DEFAULT_THEME = "solar_lab"


def build_stylesheet(t: Theme) -> str:
    return f"""
    QMainWindow, QWidget {{
        background-color: {t.bg_app};
        color: {t.text};
        font-family: "Lato", "Noto Sans", "Ubuntu", sans-serif;
        font-size: 14.5px;
    }}
    QLabel, QCheckBox {{
        background-color: transparent;
        border: none;
    }}
    QScrollArea {{
        border: none;
        background: transparent;
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 10px;
        margin: 2px;
    }}
    QScrollBar::handle:vertical {{
        background: {t.border_strong};
        border-radius: 5px;
        min-height: 28px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    QFrame#Sidebar {{
        background-color: {t.bg_sidebar};
        border-right: 1px solid {t.border};
    }}
    QFrame#Card {{
        background-color: {t.bg_card};
        border: 1px solid {t.border};
        border-radius: 14px;
    }}
    QFrame#CardAlt {{
        background-color: {t.bg_card_alt};
        border: 1px solid {t.border};
        border-radius: 12px;
    }}
    QFrame#AnalogyCard {{
        background-color: {t.warm_soft};
        border: 1px solid {t.warm};
        border-radius: 14px;
    }}
    QFrame#RealWorldCard {{
        background-color: {t.success_soft};
        border: 1px solid {t.success};
        border-radius: 14px;
    }}
    QFrame#ResearchCard {{
        background-color: {t.purple_soft};
        border: 1px solid {t.purple};
        border-radius: 14px;
    }}
    QFrame#FormulaCard {{
        background-color: {t.accent_soft};
        border: 1px solid {t.accent};
        border-radius: 12px;
    }}
    QFrame#AlertBanner {{
        background-color: {t.danger_soft};
        border: 2px solid {t.danger};
        border-radius: 10px;
    }}
    QPushButton {{
        background-color: {t.bg_card};
        color: {t.text};
        border: 1.5px solid {t.border_strong};
        border-radius: 10px;
        padding: 7px 14px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        border-color: {t.accent};
        background-color: {t.accent_soft};
        color: {t.accent};
    }}
    QPushButton#PrimaryBtn {{
        background-color: {t.accent};
        color: #FFFFFF;
        border: 1.5px solid {t.accent};
    }}
    QPushButton#PrimaryBtn:hover {{
        background-color: {t.accent_hover};
        color: #FFFFFF;
    }}
    QPushButton#SuccessBtn {{
        background-color: {t.success};
        color: #FFFFFF;
        border: 1.5px solid {t.success};
    }}
    QPushButton#SuccessBtn:hover {{
        background-color: #047857;
        color: #FFFFFF;
    }}
    QPushButton#WarmBtn {{
        background-color: {t.warm};
        color: #FFFFFF;
        border: 1.5px solid {t.warm};
    }}
    QPushButton#DangerBtn {{
        background-color: {t.danger_soft};
        color: {t.danger};
        border: 1.5px solid {t.danger};
    }}
    QPushButton#NavBtn {{
        text-align: left;
        background-color: transparent;
        border: 1.5px solid transparent;
        border-radius: 10px;
        padding: 9px 12px;
        color: {t.text_muted};
        font-weight: 600;
    }}
    QPushButton#NavBtn:hover {{
        background-color: {t.bg_card_alt};
        color: {t.text};
    }}
    QPushButton#NavBtnActive {{
        text-align: left;
        background-color: {t.accent_soft};
        border: 1.5px solid {t.accent};
        border-radius: 10px;
        padding: 9px 12px;
        color: {t.accent};
        font-weight: 700;
    }}
    QLineEdit, QTextEdit, QPlainTextEdit, QComboBox, QDoubleSpinBox, QSpinBox {{
        background-color: {t.bg_input};
        color: {t.text};
        border: 1.5px solid {t.border_strong};
        border-radius: 9px;
        padding: 6px 10px;
    }}
    QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QComboBox:focus {{
        border-color: {t.accent};
    }}
    QTabWidget::pane {{
        border: 1px solid {t.border};
        border-radius: 12px;
        background-color: {t.bg_card};
    }}
    QTabBar::tab {{
        background: {t.bg_card_alt};
        color: {t.text_muted};
        border: 1px solid {t.border};
        border-bottom: none;
        border-top-left-radius: 10px;
        border-top-right-radius: 10px;
        padding: 8px 16px;
        margin-right: 4px;
        font-weight: 600;
    }}
    QTabBar::tab:selected {{
        background: {t.bg_card};
        color: {t.accent};
        border-color: {t.accent};
    }}
    QProgressBar {{
        border: none;
        border-radius: 7px;
        background-color: {t.bg_card_alt};
        height: 12px;
        text-align: center;
    }}
    QProgressBar::chunk {{
        border-radius: 7px;
        background-color: {t.success};
    }}
    QLabel#Muted {{
        color: {t.text_muted};
    }}
    QLabel#Title {{
        font-size: 24px;
        font-weight: 800;
        color: {t.text};
        letter-spacing: -0.3px;
    }}
    QLabel#SectionTitle {{
        font-size: 15.5px;
        font-weight: 800;
        color: {t.text};
    }}
    QLabel#Badge {{
        background-color: {t.accent_soft};
        color: {t.accent};
        border-radius: 8px;
        padding: 2px 8px;
        font-size: 11px;
        font-weight: 700;
    }}
    QLabel#BadgeWarm {{
        background-color: {t.warm_soft};
        color: {t.warm};
        border-radius: 8px;
        padding: 2px 8px;
        font-size: 11px;
        font-weight: 700;
    }}
    QLabel#BadgeOk {{
        background-color: {t.success_soft};
        color: {t.success};
        border-radius: 8px;
        padding: 2px 8px;
        font-size: 11px;
        font-weight: 700;
    }}
    QSlider::groove:horizontal {{
        height: 6px;
        background: {t.bg_card_alt};
        border-radius: 3px;
    }}
    QSlider::sub-page:horizontal {{
        background: {t.accent};
        border-radius: 3px;
    }}
    QSlider::handle:horizontal {{
        background: {t.accent};
        border: 2px solid #FFFFFF;
        width: 16px;
        height: 16px;
        margin: -5px 0;
        border-radius: 8px;
    }}
    """
