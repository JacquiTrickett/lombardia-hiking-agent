# Lombardia hiking agent

This project tests whether an agent can turn a hike request in everyday language into a list of trails that meet the user's criteria. 
It combines saved OSM2CAI trail records with driving evidence to documented trailheads. 
In the original evaluation, saved forecasts informed timing advice when the trailhead and date matched. 
After the evaluation, I added a live mode that fetches fresh driving estimates and forecasts for new requests.

## Submission contents

| Part | Where to find it |
| --- | --- |
| Agent code | [Main search entry point](src/07_hiking_agent.py), [supporting Python code](src/) and the [autonomous-run code](autonomous-run/src/) |
| Error analysis | [`mistakes.md`](mistakes.md) documents the errors, how they were found, and the corrections and retests. |
| One-page reflection | [Submission PDF](reflection.pdf) · [Editable Markdown copy](reflection.md) |

## Evidence and project layout

- [Supporting project findings](project-findings.md) covers the research question, results and verification.
- [`AGENTS.md`](AGENTS.md) holds the standing project instructions. [`plan.md`](plan.md) records the question, theory and test design.
- [`data/raw/`](data/raw/) contains the original JSON catalogue snapshot downloaded from the OSM2CAI API. The [data dictionary](data/README.md) explains the sources, fields and units. The [download script](src/download_trails.py) shows how the trail records were collected.
- [`results/session_3/guided/`](results/session_3/guided/) contains the approved Bergamo request, guided results and saved driving and forecast responses.
- [`autonomous-run/`](autonomous-run/) contains the separate run's inputs, scripts, decisions and [comparison with the guided run](autonomous-run/results/comparison.md).
- [`results/session_4/`](results/session_4/) contains the scenario tests, road-distance baseline, Lecco case and handoff evidence. [`report-log.md`](report-log.md) records the prompts, workflow decisions and manual checks.

## Reproduce the main Bergamo check

From the repository root, use Python 3.14 and the saved inputs included in the repository.

```sh
python3 -B src/07_hiking_agent.py \
  --activity hiking --difficulty T --difficulty E \
  --origin 'Bergamo railway station' --date 2026-12-06 \
  --road-km 25 --hike-km 8 --ascent-m 400
```

The search should report San Giorgio as the sole confirmed match and show the count before shortlisting. [Verified results, `src/06_verify_bergamo_scenarios.py`](results/session_4/bergamo_checks.md)

The replay uses fixed routing and forecast snapshots. Search coverage depends on the documented trailheads and saved driving routes. Forecasts describe modelled conditions for the saved dates and locations. [Project findings and limitations](project-findings.md)

## Request fresh driving estimates and weather forecasts

For a real hiking request in Codex, give your starting point, hike date and limits. The agent uses `--live` for fresh car routes and forecasts. For a new named place or address, provide its road-accessible map pin in **longitude, latitude** order. The tool also knows the saved Bergamo railway station point and the documented Via Sassi point near Lecco railway station.

```sh
python3 -B src/07_hiking_agent.py \
  --live --origin 'Spinone al Lago town hall' \
  --origin-coordinates 9.919283 45.764133 \
  --activity hiking --difficulty T --difficulty E --date 2026-12-07 \
  --road-km 25 --hike-km 8 --ascent-m 400
```

Replace the example date with your intended hike date. Use `--live-routing` if you want to refresh driving estimates alone. Both options cover the directly documented San Giorgio and Spinone al Lago trailheads. Driving time is a car estimate. A result with no usable route, or a road-network point more than 100 m from the requested pin, remains unconfirmed. [FOSSGIS routing service](https://routing.openstreetmap.de/about.html) · [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [Fix the map](https://www.openstreetmap.org/)

In `--live` mode, the agent checks the hike and driving limits, ranks qualifying hikes, and requests an Open-Meteo forecast for the shortlisted trailheads on the selected date. It reports temperatures, precipitation, snow, gusts and daylight in local time. If the date is outside the forecast window or the service fails, weather is unknown and the count under the hiking and driving limits is still shown. The local `results/live-routing/` and `results/live-weather/` folders hold the provider responses. The saved Bergamo and Lecco searches remain available for reproducing the project evaluation. [Open-Meteo forecast documentation](https://open-meteo.com/en/docs)

The example above was tested from the public Spinone al Lago town hall pin. [Driving response](results/session_4/live-trip-public-test/routing.json) · [Forecast response](results/session_4/live-trip-public-test/forecast.json) · [Verification in the report log](report-log.md#post-evaluation-extension--fresh-driving-estimates-and-weather-together)
