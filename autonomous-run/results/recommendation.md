# Bergamo hiking recommendation for Sunday, 6 December 2026

**Choose the San Giorgio loop (CAI 651A) in Zandobbio, with a start around 11:00 local time if visibility and footing are good.** The saved evidence confirms **1 eligible hike** before applying the shortlist limit of 3. This report uses the corrected geometry check.

| Hike | Trailhead | Road distance from Bergamo railway station | Estimated drive | Route type and CAI grade | Whole-hike distance | Whole-hike ascent |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| San Giorgio (651A), trail file `12496778` | San Giorgio in Campis, 45.679070° N, 9.866880° E | 17.402 km | about 22 min | Mapped loop, T | 3.8 km | 75 m |

The published trailhead is about 0.35 m from the catalogue’s first stored point. The municipality describes paved access near the church. The saved FOSSGIS OSRM car route starts at Bergamo railway station, where the model snaps the request about 28 m to Piazzale Guglielmo Marconi. The destination snaps about 0.34 m from the trailhead. The evidence gives no separate parking destination or approach walk for this route. The catalogue marks the trail passable in its saved status entry, dated January 2025. Current footing and passability remain unknown. [OSM2CAI trail record](https://osm2cai.cai.it/hiking-route/id/1420) · [Trailhead coordinate](https://hikeandfork.com/it/sentieri/san-giorgio-loop/) · [Comune di Zandobbio access](https://comune.zandobbio.bg.it/luoghi/1886211/chiesa-san-giorgio-campis) · [Saved trailhead observations](../evidence/trailhead_sources.md) · [Saved car routing](../evidence/04c_routing_evidence.json)

## Forecast and timing

The saved Open-Meteo run was retrieved on 4 December for 6 December in Europe/Rome. The requested point matches the San Giorgio trailhead, and the returned model grid point is about 1.12 km away. The model forecasts 0 mm of precipitation, a daily high of 8.9 °C and sunset at 16:36. At 08:00 it feels like −0.5 °C with 6.6 km modeled visibility. Visibility improves to 28.7 km at 11:00 and 20.7 km at noon, then drops to 5.4 km at 13:00 and 3.0 km at 14:00. This favors a late-morning start. The regional outlook allows for persistent lowland fog, and the national alert bulletin saved with the run does not cover Sunday. Local visibility, frost on the path, and Sunday alert status remain uncertain. Forecast coverage applies only to San Giorgio, so there is no like-for-like weather comparison with the excluded routes. [Saved forecast and official outlook summaries](../evidence/05_weather_evidence.json)

## Filter counts

Counts refer to catalogue records. Each removal is attributed to the first filter where the record failed to qualify. The corrected geometry check confirms 309 route types, up from 301. Eight additional trails passed geometry. Two lacked usable distance, four exceeded the distance limit, and one exceeded the ascent limit. Monte Magno (CAI 506) was the sole addition at the hiking stage, raising the count from 118 to 119. Its mapped loop includes a shared approach recorded twice. The saved evidence does not corroborate its trailhead or supply a drive to it. [Original counts](bergamo_before_geometry_fix.json) · [Geometry review](comparison.md#review-of-the-16-geometry-exclusions)

| Filter | Removed | Rows remaining | Reason for removal |
| --- | ---: | ---: | --- |
| Indexed catalogue | 0 | 1,436 | All indexed IDs have a matching file and all files appear in the index |
| CAI T or E | 176 | 1,260 | Grade outside T or E |
| Confirmed mapped route type | 951 | 309 | 904 lacked the loop flag, 5 had disconnected traces at stored vertices, 38 lacked a complete closed walk, and 4 lacked a confirmed outbound path between two termini |
| Usable whole-hike distance | 2 | 307 | Missing or unusable mapped distance |
| Whole-hike distance at most 8 km | 124 | 183 | Whole hike exceeded the distance limit |
| Usable whole-hike ascent | 0 | 183 | All remaining records had the required elevation values |
| Whole-hike ascent at most 400 m | 64 | 119 | Whole hike exceeded the ascent limit |
| Documented trailhead | 117 | 2 | 116 lacked corroboration in the saved evidence and 1 had documented access to the mapped start on foot only |
| Saved car route from station to trailhead | 0 | 2 | Both documented destinations had distance and time |
| Car route at most 25 km | 1 | **1** | Spinone al Lago exceeded the road limit |

## Excluded options with source evidence

- **Spinone al Lago (605, `12252749`)** is a CAI E mapped loop of **3.6 km and 275 m ascent**. The drive to the documented town-hall start at Via Giuseppe Verdi 17 is **25.211 km and about 34 min**. This exceeds the limit by about 211 m. The saved alternative-route request returned one route with the same distance and duration. CAI mentions nearby parking. The file routes to the published town-hall start, with a snap of about 12 m to Via Giuseppe Verdi. The evidence supplies no routed separate parking endpoint or quantified parking walk. Weather is unknown for this route. [OSM2CAI trail record](https://osm2cai.cai.it/hiking-route/id/351) · [CAI Bergamo](https://www.caibergamo.it/geoportale/sentieri/605) · [Local trail guide](https://invalcavallina.it/esperienza/spinone-al-lago-bianzano/) · [Saved car routing](../evidence/04c_routing_evidence.json)
- **Cresta Monte Pranza (622A, `12247074`)** is a CAI E ridge segment. Retracing the mapped segment gives **1.6 km and 105 m ascent for the segment alone**. CAI describes reaching the ridge junction on foot via trail 622 from Vigano San Martino. The approximate 660 m net rise on that documented approach already exceeds the hike’s ascent cap. The exact combined distance and ascent are unconfirmed, and the saved evidence has no station-to-trailhead drive distance or time. Weather is unknown for this route. [OSM2CAI trail record](https://osm2cai.cai.it/hiking-route/id/16) · [CAI Bergamo route 622](https://www.caibergamo.it/geoportale/sentieri/622) · [Saved trailhead observations](../evidence/trailhead_sources.md)

## Verification

A separate check worked from the saved car-routing destinations back to the catalogue and reproduced the count. Both documented destinations were mapped loops that met the hiking limits. San Giorgio’s 17,401.6 m road result passes the 25,000 m limit, while Spinone al Lago’s 25,210.8 m result exceeds it. An independent walk reconstruction agreed with the filter’s route-type decision for every T/E record. It checked whether a continuous walk used every stored edge occurrence and reached the required endpoints. The verifier also reconciled the ledger, matched the forecast’s location, date and reported values to the saved forecast, and reproduced both generated data files byte for byte. The input fingerprint matched the fingerprint taken before analysis.

`src/analyze_bergamo.py` produced [the numerical and source audit](bergamo_audit.json) and [the row-level filter ledger](filter_ledger.csv). `src/verify_bergamo.py` produced [the verification log](verification.txt). See [analysis choices](choices.md) for the method and limitations.
