# AGENTS.md — Standing Instructions

Operating rules for the agent working in this repository.

## Project layout

```
hiking-agent/
├── AGENTS.md       standing instructions for the agent (this file)
├── plan.md         research question, theory, and test design
├── data/raw/       original catalogue snapshot
├── data/downloads/ output from the optional catalogue downloader
├── src/            data-processing scripts and reusable tool modules
├── results/        saved analysis outputs and supporting evidence
└── mistakes.md     error analysis, corrections, and retests
```

## Data reference

See `data/README.md` for source files, field definitions, units, and missing values.

## Rules

## Required starter rules

1. Never modify anything in data/raw/.
2. After every filter, merge or drop, print the number of rows and the reason.
3. Every number in a write-up comes from a file in results/; name the script that made it.
4. Follow plan.md. Ask before changing anything in it, and list every analysis choice you make.
5. Fix random seeds, and log the prompt, output and model name of every model call.
6. No causal claims unless the design supports them. Say "I am not sure" when you are not.

## Additional project rules

1. For route geometry, join every consecutive saved longitude and latitude pair. Include shared interior vertices across segments before labelling a trace disconnected. If the connected trace branches and the intended outbound path is unclear, record the route totals as unconfirmed and explain why.
2. Verify loop closure across the complete trace and preserve how often each mapped edge is recorded. A repeated approach can be part of a complete closed outing. A loop flag or a match between the first and last stored points alone is insufficient. Verify any missing return or connector and its contribution to the whole-hike totals before counting the route as eligible.
3. After changing a geometry rule, retest the affected raw trail examples and compare both the intermediate filter counts and the final eligibility result. Keep the original result, correction, and retest evidence linked in `mistakes.md`.
4. Verify eligible membership and counts separately from shortlist order. Compare IDs as sets when checking membership, then check the displayed order against the stated ranking rule.
5. For a hiking request in this project, read the activity and difficulty sections in `data/README.md`. Interpret the user's message into activity and grade choices, then use `src/07_hiking_agent.py`. Pass the activity only when it is explicit or established in the conversation. Repeat `--difficulty` for each ordinary hiking grade or rating. Repeat `--ferrata-grade` for each specific via ferrata grade. Carry forward the origin, date, and other limits on follow-up unless the user changes them. If the user names a saved trip summary, read it and apply only the changes they request. If essential trip details are still missing, ask for them before running the search. For via ferrata, explain the equipment and experience required and use `--ferrata-ready` only after the user explicitly confirms both readiness and that this activity should be included.
6. For planning a new hike, use `src/07_hiking_agent.py --live` to get fresh car-route distances and estimated drive times, then request forecasts for the shortlisted trailheads on the requested date. Live routing currently covers the documented San Giorgio and Spinone al Lago trailheads. Use a documented origin or ask for a road-accessible map pin and pass it as `--origin-coordinates LONGITUDE LATITUDE`. For timing advice, use the hourly forecast saved for the requested trailhead and date. Cite the response files, state which trailheads the search covers, and report missing forecasts as unknown. Keep weather advice separate from the count under the hiking and driving limits. For saved-evidence evaluations, use the fixed snapshots and omit the live option.
