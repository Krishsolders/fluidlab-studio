# FluidLab Studio — Architecture Overview

FluidLab Studio is a lightweight, offline-first, cross-platform desktop application built with **Rust + Tauri v2 + Vite + TypeScript + Tailwind CSS + KaTeX**.

## High-Level Layers

```text
┌──────────────────────────────────────────────────────────┐
│  Frontend (frontend/) — Vite + TypeScript + KaTeX        │
│  • Open 5-Level Learn View (no gating)                   │
│  • ISO 1219 / IS 7513 SVG Simulator + Canvas Oscilloscope│
│  • MCQ Bank, Calculators, Pluggable Hands-On Labs        │
└──────────────────────────┬───────────────────────────────┘
                           │ Tauri v2 IPC (or browser fallback)
┌──────────────────────────▼───────────────────────────────┐
│  src-tauri/ — Thin IPC Command Layer                     │
│  Manages AppState (Mutex-guarded solver, control, DB)    │
└───────────┬──────────────────────────┬───────────────────┘
            │                          │
┌───────────▼──────────┐   ┌───────────▼──────────┐   ┌───────────────────────┐
│  crates/fluid-core   │   │  crates/control-core │   │ crates/curriculum-core│
│  • 1 kHz nodal solver│   │  • ControlEngine     │   │ • Bundled SQLite      │
│  • ISO VG / Re / ΔP  │   │  • VirtualIOBus      │   │ • Idempotent JSON seed│
│  • Overlap detector  │   │  • 24V Relay Ladder  │   │ • Dynamic lab loader  │
└──────────────────────┘   └──────────────────────┘   └───────────────────────┘
```

## Key Design Decisions

1. **Decoupled Control Bus (`VirtualIOBus`)**: `fluid-core` never imports relay or PLC internals. Physical sensors write `DI`/`AI`, control logic executes `scan(&mut dyn VirtualIOBus, dt_s)`, and actuators read `DO`/`AO`.
2. **1 kHz Fixed-Timestep Physics → 60 FPS UI**: Each animation frame steps the solver 16 times (`dt = 0.001 s`), giving numerically stable compressible-air and hydraulic chamber integration.
3. **Zero Gating**: Completion badges and MCQ scores exist purely for self-assessment. Every module and lab is freely accessible.
4. **Offline-First Storage**: `rusqlite` bundles SQLite directly into the binary. JSON seeds live in `data/seed/`. Optional online sync hooks never block startup.
5. **Dual-Mode Frontend**: Automatically invokes Tauri Rust commands when running inside the native shell, and transparently falls back to bundled JSON + `localStorage` + `simEngine.ts` in browser preview mode.
