# Session 4 · Bergamo test results

Script: `src/06_verify_bergamo_scenarios.py`. The checks use the saved driving responses, documented trailheads, raw trail measurements, and forecast.

| Candidate | Drive (km) | Whole hike (km) | Ascent (m) | CAI grade | Saved forecast |
| --- | ---: | ---: | ---: | --- | --- |
| San Giorgio loop (651A) | 17.4016 | 3.8 | 75 | T | Available |
| Spinone al Lago loop (605) | 25.2108 | 3.6 | 275 | E | Unknown |

| Case | Recalculated count | Saved count | Eligible hikes in order | Verdict |
| --- | ---: | ---: | --- | --- |
| 25 km drive, 8 km hike | 1 | 1 | San Giorgio loop (651A) | Pass |
| 26 km drive, 8 km hike | 2 | 2 | San Giorgio loop (651A), Spinone al Lago loop (605) | Pass |
| 25 km drive, 3.7 km hike | 0 | 0 | None | Pass |

The approved request and the copied driving and forecast inputs matched byte for byte. The calculation verifies results within the supplied routing evidence.
