# Bergamo comparison of guided and autonomous runs

**Both runs confirmed one eligible hike before shortlisting and recommended the San Giorgio loop for Sunday, 6 December 2026.** They also agreed on the two named exclusions. The intermediate counts differ because the runs used different checks for mapped route type and geographic proximity.

| Trail | Guided result | Autonomous result | Evidence behind the outcome |
| --- | --- | --- | --- |
| **San Giorgio (651A)** | Sole eligible hike | Sole eligible hike | The documented trailhead matches the mapped start. The CAI T loop is 3.8 km with 75 m ascent. The saved car route is 17.4016 km and about 22 min. |
| **Spinone al Lago (605)** | Excluded on road distance | Excluded on road distance | The CAI E loop is 3.6 km with 275 m ascent. The route to the documented town-hall start took an estimated 34 min and measured 25.2108 km, about 211 m over the cap. The saved alternatives request repeated the same result. |
| **Monte Pranzà ridge (622A)** | Excluded at trailhead review | Excluded at trailhead review | The trail starts at a ridge junction with a documented foot approach from Vigano San Martino. The junction is roughly 660 m higher than the published start, so the approach alone exceeds the 400 m ascent cap. The autonomous run also reported the ridge segment as 1.6 km and 105 m if retraced. The saved evidence supplies no confirmed drive to the mapped start or exact combined outing totals. |

[Guided trailhead review](../../results/session_3/guided/04b_trailhead_verification.md) · [Guided road results](../../results/session_3/guided/04c_road_route_results.md) · [Autonomous recommendation and exclusions](recommendation.md) · [Shared routing evidence](../evidence/04c_routing_evidence.json)

## Why the intermediate counts differ

- Both runs started with **1,436** catalogue records and retained **1,260** at CAI T or E. The guided run used the catalogue’s loop flag and recorded measurements to find **134** hikes within the hiking limits. The original autonomous run required a connected chain of segment endpoints and found **118**. The comparison identified **16** guided-only hiking passes. The original filter recorded **14** as topology mismatches and **2** as disconnected at segment endpoints. The corrected rerun below reduces the difference to **15**.
- The guided run then used a straight-line lower bound to screen out **131** of its **134** hiking passes before checking trailheads. All **3** remaining candidates also passed the autonomous hiking filters. The autonomous run used no geographic prescreen and carried the wider pool to its saved-trailhead check. Both runs ended that check with the same **2** documented starts and the road check with **1** confirmed hike. Road eligibility for records without a confirmed trailhead and car route remains open.
- The earlier guided straight-line report had **0** confirmed hikes under its named-start and ordered-geometry rule. The later guided trailhead review recovered both documented starts using saved source evidence. The final guided road results are the comparable outcome for the revised road-based request.

[Earlier guided straight-line results](../../results/session_3/guided/04_filter_results.md) · [Guided trailhead counts](../../results/session_3/guided/04b_trailhead_verification.md) · [Autonomous filter decisions](choices.md) · [Original comparison audit](comparison_before_geometry_fix.json)

## Review of the 16 geometry exclusions

**One exclusion was too strict.** Monte Magno (506) is a complete mapped outing with a loop and a shared approach recorded twice. The other **15** still lack a confirmed full route or whole-hike totals under the saved evidence, although the original reason was misleading for the two records labelled disconnected.

The review joined every pair of consecutive saved horizontal vertices, including matches at interior vertices. It checked the shape both with and without repeated edges, then read the saved loop flags, route notes, distance and ascent. The gaps below are straight-line separations between trace endpoints. Spur and connector lengths are sums of mapped edges. For open chains, the review also searched the saved catalogue for another trace matching both endpoints exactly.

| Trail file · CAI ref | What the saved trace shows | Review decision |
| --- | --- | --- |
| `4558985` · 506 | A ring and a 615 m approach whose 43 edges all appear twice. Every stored edge can be traversed with its recorded multiplicity in one closed walk. | **Accept at the hiking stage.** The trace corroborates the circular flag, and the saved CAI E totals of 6.8 km and 357 m pass. The original simple-ring requirement rejected the recorded shared approach. |
| `11092843` · 222 | Open chain with endpoints 861 m apart. | The circular flag lacks a mapped return. Whole-hike totals remain unconfirmed. |
| `12275702` · 233A | Open chain with endpoints 1.43 km apart. The saved description names trail 233 as the return. Catalogue file `9807829` joins both endpoints along about 1.79 km of mapped trail 233. | The combined trace closes. The connector’s ascent and its inclusion in the reported ascent are unconfirmed, so the full outing remains unconfirmed. |
| `14047739` · 121F | Open chain with an 11.85 m gap. A single mapped edge in trail 121, catalogue file `2128626`, joins both ends exactly. | The combined traces show a plausible loop. The source does not identify this edge as the intended connector or establish its contribution to the reported ascent. |
| `14714406` · 525 | Open chain with a 6.23 m gap. The saved name identifies a historic loop. | Plausible loop with a small mapping gap. The saved trace does not show the connection. |
| `5370009` · 489 | Open chain with endpoints 378 m apart. | The circular flag lacks a mapped return. Whole-hike totals remain unconfirmed. |
| `5402071` · 230 | Open chain with endpoints 1.53 km apart. | The circular flag lacks a mapped return. Whole-hike totals remain unconfirmed. |
| `8899522` · 612 | Open chain with a 7.67 m gap. The saved name identifies the kilns loop. | Plausible loop with a small mapping gap. The saved trace does not show the connection. |
| `12900130` · 154 | Closed ring and a 26 m singly mapped spur joined at an interior vertex. | The ring exists. The record leaves it unclear whether the published totals include a return on the spur or apply to the ring alone. |
| `14458952` · 419 | Closed ring and a 399 m singly mapped spur. | The ring exists. The published totals cannot be assigned confidently to the ring alone or to a closed outing including the spur. |
| `15003444` · 464 | Closed ring and a 110 m singly mapped spur. | The ring exists. Coverage of the return on the spur in the published totals is unconfirmed. |
| `15713902` · 914 | Closed ring and a 386 m singly mapped spur. | The ring exists. Coverage of the return on the spur in the published totals is unconfirmed. |
| `5370008` · 488 | Closed ring and a 107 m singly mapped spur. | The ring exists. Coverage of the return on the spur in the published totals is unconfirmed. |
| `2858428` · 309 | Ring with two spurs. The 439 m spur is recorded twice and the 42 m spur once. The saved name describes a return to Velate. | A circular outing is plausible. The trace leaves the short spur’s return unresolved, so the recorded edges do not describe a complete closed walk. |
| `4225834` · 161 | Connected at a saved interior vertex. The trace has three arms of about 2.00 km, 434 m, and 50 m. The saved name mentions Voltino, Monte Bestone and BVG. | The original disconnected label was wrong. The branches leave the intended outbound path and the applicability of the saved out-and-back totals unconfirmed. |
| `8042203` · 142 | Connected at a saved interior vertex. Two arms form the main line and the third is a single 1.12 m edge. | The original disconnected label was wrong. The tiny spur is a plausible digitizing artifact, but removing it to infer a single route would require an assumption about the saved trace. |

The portions of trails 233 and 121 that join the endpoints have only zero values in the saved elevation ordinate. Their full-trail ascent figures cannot establish the ascent of these portions. [CAI route 233](https://osm2cai.cai.it/hiking-route/id/9507) · [CAI route 121](https://osm2cai.cai.it/hiking-route/id/4981)

The corrected rerun accepted Monte Magno at the hiking stage, increasing the tally from **118 to 119**. All **16** reviewed records fail the guided geometric proximity screen, and none has a saved car route. The eligible count remains **one** and the recommendation remains **San Giorgio**. `src/review_bergamo_geometry.py` produced the [per-trail geometry measurements and saved attributes](geometry_review_audit.json).

## Corrected autonomous rerun

The updated check joined all stored vertices and retained repeated edges. It confirmed **309** route types, up from **301**. Of the **8** additions, **2** lacked usable distance, **4** exceeded the whole-hike distance cap and **1** exceeded the ascent cap. Monte Magno was the only addition to the hiking-stage pool. Among the original **16** guided-only passes, **13** still lack a confirmed full loop and **2** still lack a confirmed outbound path between two termini. The two traces previously labelled disconnected now have the latter reason. Neither road result nor the forecast recommendation changed. [Corrected autonomous audit](bergamo_audit.json) · [Corrected comparison audit](comparison_audit.json) · [Verification log](verification.txt)

## Weather and timing

Both runs used the same saved San Giorgio forecast and favored late morning. The guided run suggested **10:00–12:00** local time. The autonomous run picked **around 11:00** within that window, when modeled visibility reached **28.72 km**, compared with **5.36 km** at **13:00**. Both retained uncertainty about trail conditions and Sunday alert status. The forecast affected timing without changing eligibility. [Guided weather assessment](../../results/session_3/guided/05_weather_assessment.md) · [Shared forecast](../evidence/05_weather_evidence.json) · [Autonomous forecast assessment](recommendation.md#forecast-and-timing)

## Reproduction

`src/compare_bergamo_runs.py` produced [the corrected comparison audit](comparison_audit.json). It confirmed byte-for-byte matches for the request, catalogue index and all trail files, routing JSON, and forecast JSON. It also reproduced the four archived guided reports using `04_filter_guided_bergamo.py`, `04b_verify_trailheads.py`, `04c_filter_road_routes.py`, and `05_report_weather.py`. The comparison cross-checked the guided candidate IDs against the [autonomous filter ledger](filter_ledger.csv) and [audit](bergamo_audit.json) generated by `src/analyze_bergamo.py`. The two runs share routing and forecast inputs, so agreement establishes reproducibility with the supplied evidence.
