# Session 1 · First read-only data report

Source files are in `data/raw/`. Script: `src/01_inspect_raw_data.py`.

## Coverage and structure

- The index lists **1,436 trail IDs** and the folder contains **1,436 trail JSON files**.
- Indexed IDs without a file: 0. Files without an indexed ID: 0.
- Record types: {'Feature': 1436}. Geometry types: {'MultiLineString': 1436}.

## Fields relevant to recommendations

| Field | Numbers | Text | JSON null | Key absent |
| --- | ---: | ---: | ---: | ---: |
| `distance` | 1,399 | 0 | 37 | 0 |
| `ascent` | 1,396 | 1 | 39 | 0 |
| `cai_scale` | 0 | 1,436 | 0 | 0 |
| `duration_forward` | 1,409 | 1 | 26 | 0 |
| `duration_backward` | 1,401 | 0 | 35 | 0 |

Difficulty codes recorded in `cai_scale`: `E` (1,121), `EE` (171), `T` (139), `EEA` (4), `EEA:F` (1).
Forecast-like property names found by the name scan: 0.
Confirm units, difficulty definitions, and the distance convention during the data dictionary step. Use separate forecast evidence for weather comparisons.

## Source examples for hand verification

- `data/raw/downloaded_trails/10753358.json`: `distance` = `1.9`, `ascent` = `219`, `cai_scale` = `"E"`.
- `data/raw/downloaded_trails/11067712.json`: `distance` = `null`, `ascent` = `null`.
