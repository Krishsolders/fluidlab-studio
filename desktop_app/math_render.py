"""
Crisp textbook-grade math rendering using matplotlib mathtext + SymPy algebra!
Zero raw LaTeX, zero broken fractions, zero external LaTeX install required.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sympy as sp
from PyQt6.QtGui import QPixmap

_CACHE_DIR = Path.home() / ".fluidlab_studio" / "math_cache"
_CACHE_DIR.mkdir(parents=True, exist_ok=True)


def clean_rich_text(raw: str) -> str:
    """
    Convert any raw Markdown backticks and ASCII subscripts into clean,
    defect-free HTML suitable for QLabel rich text.
    """
    s = raw
    # Convert `code` -> crisp styled inline pill text (NO ugly backticks!)
    s = re.sub(
        r"`([^`]+)`",
        r'<span style="font-family:monospace; font-weight:700; background:#E2E8F0; padding:1px 4px; border-radius:4px;">\1</span>',
        s,
    )
    # Clean common ASCII subscripts in prose so text reads like a real textbook!
    sub_map = [
        ("F_ext", "F<sub>ext</sub>"),
        ("F_ret", "F<sub>ret</sub>"),
        ("F_regen", "F<sub>regen</sub>"),
        ("A_p", "A<sub>p</sub>"),
        ("A_r", "A<sub>r</sub>"),
        ("A_ann", "A<sub>ann</sub>"),
        ("A_rod", "A<sub>rod</sub>"),
        ("A_cap", "A<sub>cap</sub>"),
        ("P_hyd", "P<sub>hyd</sub>"),
        ("P_loss", "P<sub>loss</sub>"),
        ("P_A", "P<sub>A</sub>"),
        ("P_B", "P<sub>B</sub>"),
        ("p_0", "p<sub>0</sub>"),
        ("p_1", "p<sub>1</sub>"),
        ("p_2", "p<sub>2</sub>"),
        ("p_min", "p<sub>min</sub>"),
        ("p_max", "p<sub>max</sub>"),
        ("p_set", "p<sub>set</sub>"),
        ("p_abs", "p<sub>abs</sub>"),
        ("p_gauge", "p<sub>gauge</sub>"),
        ("V_0", "V<sub>0</sub>"),
        ("V_d", "V<sub>d</sub>"),
        ("Q_th", "Q<sub>th</sub>"),
        ("Q_act", "Q<sub>act</sub>"),
        ("Q_pump", "Q<sub>pump</sub>"),
        ("v_norm", "v<sub>norm</sub>"),
        ("v_regen", "v<sub>regen</sub>"),
        ("η_v", "η<sub>v</sub>"),
        ("η_m", "η<sub>m</sub>"),
        ("η_o", "η<sub>o</sub>"),
        ("C_d", "C<sub>d</sub>"),
        ("T_th", "T<sub>th</sub>"),
    ]
    for old, new in sub_map:
        s = s.replace(old, new)
    return s


def strip_backticks(raw: str) -> str:
    """Plain-text cleanup for labels/titles/diagrams."""
    return raw.replace("`", "")


def _sanitize_for_mathtext(latex: str) -> str:
    """Keep LaTeX cleanly compatible with matplotlib mathtext engine."""
    s = latex.strip()
    s = s.replace(r"\qquad", r"\quad\ ")
    s = s.replace(r"\implies", r"\Rightarrow")
    s = s.replace(r"\iff", r"\Leftrightarrow")
    s = s.replace(r"\tfrac", r"\frac")
    s = s.replace(r"\land", r"\ \mathrm{AND}\ ")
    s = re.sub(r"\\text\{([^}]*)\}", r"\\mathrm{\1}", s)
    return s


def render_equation_pixmap(latex: str, fg_color: str = "#0F172A", fontsize: int = 13) -> QPixmap | None:
    """Render a LaTeX equation to a crisp transparent high-DPI QPixmap with ZERO clipping."""
    clean_tex = _sanitize_for_mathtext(latex)
    key = hashlib.md5(f"v2|{clean_tex}|{fg_color}|{fontsize}".encode()).hexdigest()
    out_path = _CACHE_DIR / f"eq_{key}.png"
    if not out_path.exists():
        try:
            fig = plt.figure(figsize=(9.0, 1.6), dpi=180)
            fig.patch.set_alpha(0.0)
            ax = fig.add_axes([0, 0, 1, 1])
            ax.axis("off")
            ax.patch.set_alpha(0.0)
            ax.text(0.5, 0.5, f"${clean_tex}$", fontsize=fontsize, color=fg_color, ha="center", va="center")
            fig.savefig(str(out_path), dpi=180, transparent=True)
            plt.close(fig)
            # Tightly crop transparent margins using Pillow so ZERO descenders clip & boxes stay compact!
            from PIL import Image, ImageOps
            im = Image.open(out_path).convert("RGBA")
            bbox = im.getbbox()
            if bbox:
                cropped = im.crop(bbox)
                padded = ImageOps.expand(cropped, border=(10, 8, 10, 8), fill=(0, 0, 0, 0))
                padded.save(out_path)
        except Exception:
            plt.close("all")
            return None
    pm = QPixmap(str(out_path))
    if pm.isNull():
        return None
    if pm.width() > 740:
        pm = pm.scaledToWidth(740, matplotlib_smooth_flag())
    return pm


def matplotlib_smooth_flag():
    from PyQt6.QtCore import Qt
    return Qt.TransformationMode.SmoothTransformation


def sympy_rearranged_forms() -> dict[str, list[tuple[str, str]]]:
    """Use SymPy to produce guaranteed-exact rearranged forms for key fluid formulas."""
    P, F, A, Q, v, rho, D, mu, Re = sp.symbols("P F A Q v rho D mu Re", positive=True)
    pascal_eq = sp.Eq(P, F / A)
    cont_eq = sp.Eq(Q, A * v)
    re_eq = sp.Eq(Re, rho * v * D / mu)
    return {
        "l1-m1": [
            ("Solve for Pressure", f"P = {sp.latex(sp.solve(pascal_eq, P)[0])}"),
            ("Solve for Force", f"F = {sp.latex(sp.solve(pascal_eq, F)[0])}"),
            ("Solve for Area", f"A = {sp.latex(sp.solve(pascal_eq, A)[0])}"),
        ],
        "l1-m2": [
            ("Solve for Flow", f"Q = {sp.latex(sp.solve(cont_eq, Q)[0])}"),
            ("Solve for Velocity", f"v = {sp.latex(sp.solve(cont_eq, v)[0])}"),
            ("Solve for Area", f"A = {sp.latex(sp.solve(cont_eq, A)[0])}"),
        ],
        "l1-m3": [
            ("Solve for Reynolds", f"Re = {sp.latex(sp.solve(re_eq, Re)[0])}"),
            ("Max Velocity for Re", f"v = {sp.latex(sp.solve(re_eq, v)[0])}"),
            ("Min Pipe Diameter", f"D = {sp.latex(sp.solve(re_eq, D)[0])}"),
        ],
    }
