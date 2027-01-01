#!/usr/bin/env python3
"""
FluidLab Studio — Single-Command Native Desktop App Launcher!

Download the repo and simply run:
    python3 run_fluidlab.py

Opens a real, bright, interactive PyQt6 desktop window (NO browser / NO localhost).
Works 100% offline, saves your XP/notes/scores locally, and lets you toggle optional
internet features for extra info, practice questions, and AI-checked typed answers.
"""

from __future__ import annotations

import sys
from pathlib import Path


def _ensure_pyqt6():
    try:
        from PyQt6.QtWidgets import QApplication  # noqa: F401
        return True
    except ImportError:
        print("=" * 64)
        print("FluidLab Studio needs PyQt6 for its native desktop window.")
        print("Install it once with:")
        print("    pip install PyQt6")
        print("=" * 64)
        return False


def main() -> int:
    root = Path(__file__).resolve().parent
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

    if not _ensure_pyqt6():
        return 1

    from PyQt6.QtWidgets import QApplication
    from desktop_app.main_window import FluidLabWindow

    app = QApplication(sys.argv)
    app.setApplicationName("FluidLab Studio")
    app.setOrganizationName("FluidLab")

    win = FluidLabWindow(repo_root=root)
    win.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
