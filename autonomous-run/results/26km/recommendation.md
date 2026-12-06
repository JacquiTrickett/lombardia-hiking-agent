# Bergamo shortlist with a 26 km driving limit

**Two hikes qualify** before applying the three-hike display limit. The request remains for Sunday, 6 December 2026, with a whole hike of at most 8 km and 400 m ascent, graded CAI T or E. Both driving estimates are from Bergamo railway station to the documented trailhead.

| Hike | Trailhead | Road distance | Estimated drive | Route and grade | Whole hike | Ascent |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| **San Giorgio (651A)** | San Giorgio in Campis, Zandobbio | 17.402 km | 22 min | Loop, CAI T | 3.8 km | 75 m |
| **Spinone al Lago (605)** | Town hall, Via Giuseppe Verdi 17 | 25.211 km | 34 min | Loop, CAI E | 3.6 km | 275 m |

The saved route to Spinone ends by the published town-hall start. CAI mentions nearby parking, but the routing evidence supplies no separate parking destination or measured walk from it. [Saved trailhead observations](../../evidence/trailhead_sources.md) · [Saved car routes](../../evidence/04c_routing_evidence.json)

**San Giorgio remains the first choice.** It has the shorter drive, and its saved forecast favors starting around 11:00 local time if visibility and footing are good. The saved forecast covers only San Giorgio. Weather at Spinone al Lago is unknown. [Saved forecast](../../evidence/05_weather_evidence.json)

The same 119 records met the hiking limits and the same two reached the road-distance check. At 26 km both saved routes qualify, so Spinone joins the shortlist. The independent evidence-first check reproduced both eligible IDs, verified the unchanged filters and fixed inputs, and reproduced the generated files byte for byte. `src/analyze_bergamo.py --road-limit-km 26` generated the [filter counts and route checks](bergamo_audit.json) and [row ledger](filter_ledger.csv). `src/verify_bergamo.py --road-limit-km 26` generated the [verification log](verification.txt). [Original 25 km result](../recommendation.md)
