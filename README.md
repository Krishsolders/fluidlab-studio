# FluidLab Studio

An offline-first, cross-platform desktop learning environment and **FluidSIM-lite** circuit simulator aligned with **Indian Standards (BIS)** and **International Standards (ISO / IEC)**.

## Features

- **Open 5-Level Curriculum (No Locking / Gating):** 20 modules built on ingested local academic PDFs (`21MHC203J`) and enriched with BIS/ISO/IEC standards, KaTeX equations, real-world industrial examples, and Research Spotlights.
- **Interactive FluidSIM-Lite Simulator:** Pneumatic, Hydraulic, Electro-Pneumatic, and Electro-Hydraulic presets; drag-and-drop ISO 1219 / IS 7513 vector palette; snap-to-grid; undo/redo; JSON circuit save/load; dual notation toggle (`1,2,3,4,5,12,14` vs `P,T,A,B,X,Y`); live pressure-colored pipes; pilot **signal-overlap conflict detector**; virtual hover probe; and a 60 FPS HTML5 Canvas oscilloscope ($x(t)$, $v(t)$, $P_A(t)$, $P_B(t)$).
- **Decoupled Control Architecture:** `crates/control-core` exposes `ControlEngine` + `VirtualIOBus` so an IEC 61131-3 PLC engine (TON/TOF/CTU/CTD/M-bits/ST) can plug in later without modifying `crates/fluid-core`.
- **Pluggable Hands-On Labs:** Dynamic JSON manifest discovery in `data/labs/` validated against `data/labs/lab_schema.json`.
- **Offline Storage:** Bundled SQLite (`rusqlite`) stores levels, modules, MCQs, user notes, bookmarks, and self-assessment scores.
- **Interactive Calculators:** Pascal's Law, Continuity ($Q = Av$), Reynolds Number / ISO VG pressure-drop estimator, and polytropic $N_2$ accumulator sizing.

## Repository Structure

```text
crates/fluid-core/       # 1 kHz nodal physics solver, ISO VG grades, overlap detector
crates/control-core/     # ControlEngine trait, VirtualIOBus, 24V DC relay ladder solver
crates/curriculum-core/  # Bundled SQLite store, seed loader, lab manifest discovery
src-tauri/               # Thin Tauri v2 IPC command layer
frontend/                # Vite + TypeScript + Tailwind CSS + KaTeX UI
scripts/ingest_pdfs.py   # Read-only PDF extractor & watermark stripper
data/seed/               # Extracted PDF summaries, curriculum, MCQs, symbols
data/presets/            # Starter circuit JSON presets
data/labs/               # Pluggable lab manifests + lab_schema.json
docs/                    # Architecture, PLC roadmap, extending labs, standards ref
```

## Quick Start

### 1. Run Rust core unit tests
```bash
cargo test
```

### 2. Run PDF ingestion (read-only)
```bash
python3 scripts/ingest_pdfs.py --source "/run/media/krishna/Remain_ssd/Fluid project" --output data/seed
```

### 3. Build or preview the frontend
```bash
cd frontend
npm install
npm run build        # TypeScript check + Vite production bundle
npm run dev          # Live browser preview on http://localhost:5173
```

### 4. Build the Tauri v2 desktop app (Ubuntu / Debian)
Install native WebKitGTK development headers if not already present:
```bash
sudo apt install libwebkit2gtk-4.1-dev libgtk-3-dev librsvg2-dev libsoup-3.0-dev libayatana-appindicator3-dev
cargo check -p fluidlab-studio
cargo tauri dev      # requires: cargo install tauri-cli
```

## License

MIT — see [LICENSE](LICENSE).
