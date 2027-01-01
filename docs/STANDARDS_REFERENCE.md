# BIS / ISO / IEC Standards Reference

| Topic | International | Indian Standard (BIS) | FluidLab Studio Usage |
|-------|--------------|------------------------|-----------------------|
| Graphic symbols & circuit diagrams | ISO 1219-1 / ISO 1219-2 | IS 7513 | `SymbolSvg.ts`, `symbols.json`, Simulation Lab |
| Pneumatic port numbering | ISO 5599 | IS 12994 | `1, 2, 3, 4, 5, 12, 14` notation toggle |
| Hydraulic port lettering | ISO 1219 | IS 7513 | `P, T, A, B, X, Y, L` notation toggle |
| Electrical control symbols & terminals | IEC 60617 | IS 12032 | `A1–A2` coils, `13–14` NO, `11–12` NC, `24V DC` rungs |
| Viscosity grading (ISO VG) | ISO 3448 | IS 9466 | `IsoVgGrade` in `fluid-core`, Reynolds calculator |
| Hydraulic safety rules | ISO 4413 | BIS Hydraulic Safety | Relief valve & cavitation diagnostics, line velocity check |
| Pneumatic safety rules | ISO 4414 | BIS Pneumatic Safety | LOTO dump valves, muffler notes, dominant-OFF latch |
| PLC programming & scan cycle | IEC 61131-3 | — | `VirtualIOBus` & `ControlEngine` seam, Level 5 Module 4 |

## Port Mapping Quick Table

| Role | ISO 5599 / IS 12994 (Pneumatic) | ISO 1219 (Hydraulic) |
|------|---------------------------------|----------------------|
| Pressure supply | `1` | `P` |
| Working extend | `4` (`2` on 3/2) | `A` |
| Working retract | `2` | `B` |
| Exhaust / tank | `3`, `5` | `T` (`T1`, `T2`) |
| Pilot extend | `14` | `X` |
| Pilot retract | `12` | `Y` |
| External drain | `L` | `L` |
