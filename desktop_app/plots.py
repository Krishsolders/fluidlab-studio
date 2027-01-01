"""
Real, publication-quality scientific matplotlib engineering plots (200 DPI)
generated locally for FluidLab Studio — zero internet required!
"""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PyQt6.QtGui import QPixmap

_PLOT_DIR = Path.home() / ".fluidlab_studio" / "plots_v3"
_PLOT_DIR.mkdir(parents=True, exist_ok=True)


def _finish(fig, path: Path) -> QPixmap:
    fig.tight_layout(pad=1.2)
    fig.savefig(str(path), dpi=165, facecolor="#FFFFFF", edgecolor="#E2E8F0")
    plt.close(fig)
    return QPixmap(str(path))


def get_plot_pixmap(plot_key: str) -> QPixmap | None:
    path = _PLOT_DIR / f"{plot_key}.png"
    if path.exists():
        pm = QPixmap(str(path))
        if not pm.isNull():
            return pm

    plt.rcParams.update({
        "font.size": 9,
        "axes.titlesize": 10.5,
        "axes.titleweight": "bold",
        "axes.edgecolor": "#94A3B8",
        "axes.grid": True,
        "grid.alpha": 0.35,
        "grid.linestyle": "--",
    })

    if plot_key == "viscosity_temp":
        fig, ax = plt.subplots(figsize=(7.6, 3.0))
        T = np.linspace(10, 95, 120)
        for vg, col in [(22, "#0EA5E9"), (32, "#10B981"), (46, "#D97706"), (68, "#F97316"), (100, "#E11D48")]:
            # Realistic Walther-like exponential viscosity drop centered at 40 C
            nu = vg * np.exp(-0.042 * (T - 40.0))
            ax.plot(T, nu, label=f"ISO VG {vg}", linewidth=2.3, color=col)
        ax.axvline(40, color="#334155", linestyle=":", linewidth=1.4, label="40 °C Standard Ref")
        ax.axhspan(15, 65, color="#D1FAE5", alpha=0.45, label="Ideal Pump Band (15–65 cSt)")
        ax.set_yscale("log")
        ax.set_xlabel("Oil Temperature (°C)")
        ax.set_ylabel("Kinematic Viscosity ν (cSt, log scale)")
        ax.set_title("How Oil Temperature Changes Viscosity (IS 9466 / ISO 3448)")
        ax.legend(ncol=3, fontsize=7.5, frameon=True)
        return _finish(fig, path)

    if plot_key == "pascal_force_chart":
        fig, ax = plt.subplots(figsize=(7.6, 2.9))
        P = np.linspace(10, 250, 100)
        for bore_mm, col in [(40, "#0EA5E9"), (63, "#10B981"), (80, "#F59E0B"), (100, "#E11D48")]:
            A = np.pi * (bore_mm * 1e-3) ** 2 / 4
            F_kN = P * 1e5 * A / 1000
            ax.plot(P, F_kN, linewidth=2.4, color=col, label=f"Bore Ø{bore_mm} mm")
        ax.set_xlabel("Working Pressure (bar)")
        ax.set_ylabel("Theoretical Extend Force (kN)")
        ax.set_title("Cylinder Force vs. Working Pressure  (F = P × πD²/4)")
        ax.legend(ncol=2, fontsize=8.5, frameon=True)
        return _finish(fig, path)

    if plot_key == "reynolds_dp":
        fig, ax = plt.subplots(figsize=(7.6, 2.8))
        Q = np.linspace(1, 60, 100)
        dp_lam = 0.06 * Q
        dp_turb = 0.0022 * Q ** 2
        ax.plot(Q, dp_lam, linewidth=2.4, color="#059669", label="Laminar (ΔP ∝ Q, linear!)")
        ax.plot(Q, dp_turb, linewidth=2.4, color="#E11D48", label="Turbulent (ΔP ∝ Q², explodes!)")
        ax.fill_between(Q, dp_lam, dp_turb, where=(dp_turb > dp_lam), color="#FECDD3", alpha=0.45, label="Wasted Heat Zone")
        ax.set_xlabel("Flow Rate Q (L/min)")
        ax.set_ylabel("Relative Pipe ΔP (bar)")
        ax.set_title("Why Oversized Flow Spikes Pressure Loss & Overheats Oil")
        ax.legend(fontsize=8, frameon=True)
        return _finish(fig, path)

    if plot_key == "pump_efficiency":
        fig, ax = plt.subplots(figsize=(7.6, 2.8))
        P = np.linspace(20, 350, 80)
        gear = np.clip(84 - 0.09 * (P - 20), 48, 84)
        vane = np.clip(87 - 0.07 * (P - 20), 55, 87)
        piston = np.clip(93 - 0.025 * (P - 20), 80, 93)
        ax.plot(P, piston, color="#7C3AED", linewidth=2.4, label="Axial Piston (up to 420 bar)")
        ax.plot(P, vane, color="#059669", linewidth=2.4, label="Balanced Vane (quiet, ~175 bar)")
        ax.plot(P, gear, color="#0284C7", linewidth=2.4, label="External Gear (rugged, ~250 bar)")
        ax.set_xlabel("Operating Pressure (bar)")
        ax.set_ylabel("Overall Efficiency η (%)")
        ax.set_ylim(45, 98)
        ax.set_title("Hydraulic Pump Overall Efficiency vs. Pressure")
        ax.legend(fontsize=8, frameon=True)
        return _finish(fig, path)

    if plot_key == "accumulator_pv":
        fig, ax = plt.subplots(figsize=(7.6, 2.9))
        V = np.linspace(2.2, 10.0, 120)
        p0, V0 = 72.0, 10.0
        p_iso = p0 * (V0 / V) ** 1.0
        p_adi = p0 * (V0 / V) ** 1.4
        ax.plot(V, p_adi, color="#E11D48", linewidth=2.4, label="Adiabatic (n = 1.4, fast burst < 1 min)")
        ax.plot(V, p_iso, color="#0284C7", linewidth=2.4, linestyle="--", label="Isothermal (n = 1.0, slow thermal)")
        ax.axhline(80, color="#059669", linestyle=":", label="p₁ min = 80 bar")
        ax.axhline(140, color="#D97706", linestyle=":", label="p₂ max = 140 bar")
        ax.set_ylim(50, 260)
        ax.set_xlabel("Gas Volume V (Liters)")
        ax.set_ylabel("Absolute Pressure p (bar abs)")
        ax.set_title("N₂ Bladder Accumulator: Adiabatic vs. Isothermal Compression")
        ax.legend(fontsize=7.8, frameon=True)
        return _finish(fig, path)

    if plot_key == "motion_step_3cyl":
        fig, ax = plt.subplots(figsize=(7.6, 3.1))
        steps = [0, 1, 2, 3, 4, 5, 6]
        cyl_a = [0, 1, 1, 1, 1, 1, 0]
        cyl_b = [0, 0, 1, 0, 0, 0, 0]
        cyl_c = [0, 0, 0, 0, 1, 0, 0]
        # Group shading
        ax.axvspan(0, 2, color="#BAE6FD", alpha=0.45, label="Group 1 (A+ B+)")
        ax.axvspan(2, 4, color="#FDE68A", alpha=0.45, label="Group 2 (B− C+)")
        ax.axvspan(4, 6, color="#BBF7D0", alpha=0.45, label="Group 3 (C− A−)")
        ax.plot(steps, [v + 2.6 for v in cyl_a], "-o", linewidth=2.5, color="#0284C7", label="Cyl A")
        ax.plot(steps, [v + 1.3 for v in cyl_b], "-s", linewidth=2.5, color="#D97706", label="Cyl B")
        ax.plot(steps, cyl_c, "-^", linewidth=2.5, color="#059669", label="Cyl C")
        ax.set_xticks(steps)
        ax.set_xticklabels(["Start", "1: A+", "2: B+", "3: B−", "4: C+", "5: C−", "6: A−"])
        ax.set_yticks([0.5, 1.8, 3.1])
        ax.set_yticklabels(["Cyl C", "Cyl B", "Cyl A"])
        ax.set_ylim(-0.3, 4.15)
        ax.set_title("3-Cylinder Displacement-Step Diagram:  A+ B+ | B− C+ | C− A−  (3 Groups, 2 Valves)", pad=46)
        ax.legend(ncol=3, fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.02), frameon=True)
        return _finish(fig, path)

    return None


MODULE_PLOT_MAP: dict[str, str] = {
    "l1-m1": "pascal_force_chart",
    "l1-m2": "reynolds_dp",
    "l1-m3": "viscosity_temp",
    "l2-m2": "pump_efficiency",
    "l5-m1": "motion_step_3cyl",
    "l5-m2": "motion_step_3cyl",
    "l5-m3": "accumulator_pv",
}
