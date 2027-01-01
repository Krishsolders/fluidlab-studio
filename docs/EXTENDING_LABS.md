# Extending Hands-On Labs

FluidLab Studio dynamically discovers lab manifests stored in `data/labs/*.json`.

## Schema

Every lab JSON file must conform to `data/labs/lab_schema.json`:

| Field | Required | Description |
|-------|----------|-------------|
| `id` | Yes | Unique slug (`^[a-z0-9_-]+$`) |
| `level` | Yes | Curriculum level (`1`–`5`, informational only) |
| `title` | Yes | Experiment title |
| `domain` | No | `pneumatic`, `hydraulic`, `electro-pneumatic`, `electro-hydraulic`, or `plc-bridge` |
| `estimated_minutes` | No | Suggested completion duration |
| `standards` | No | Array of BIS/ISO/IEC tags |
| `objectives` | Yes | List of learning objectives |
| `starter_circuit` | Yes | Preset ID from `data/presets/presets.json` or relative JSON path |
| `expected_telemetry_assertions` | No | Optional non-blocking hints evaluated against simulation telemetry |
| `notes` | Yes | Author notes, caveats, or grading guidance |

## Adding a New Lab

1. Copy `data/labs/lab_01_basic_dac_speed.json` to `data/labs/lab_03_my_experiment.json`.
2. Update `id`, `title`, `objectives`, `starter_circuit`, and optional `expected_telemetry_assertions`.
3. Restart the Tauri app (in desktop mode, `CurriculumStore::discover_labs` scans `data/labs/` automatically). In browser preview mode, import the JSON file inside `frontend/src/services/api.ts`.
