# Session 3 guided run · Trailhead verification

Source: `data/raw/downloaded_trails/` and the linked trail guides. Script: `src/04b_verify_trailheads.py`.

## Which trails were checked

| Screen | Records remaining | Removed | Reason |
| --- | ---: | ---: | --- |
| Full catalogue | 1,436 | — | Saved source records |
| CAI T or E | 1,260 | 176 | Grade outside the request |
| Whole-hike limits checkable and met in catalogue | 134 | 1,126 | Over a hike limit or unconfirmed totals |
| Could be within the road limit | 3 | 131 | Even the mapped straight-line lower bound exceeds 25 km |

The geographical screen uses the distance to the closest stored vertex minus half the longest mapped segment. This is a conservative lower bound for a start on the mapped route. It is not a road distance. An off-route parking point is a separate destination. 130 geometrically plausible records also have unconfirmed whole-hike totals and remain a secondary pool. This pass verified the starts of the candidates whose hiking totals had already passed.

**2 of 3 candidates have documented hike-start coordinates.** 2 were recovered after the original ordered-segment check. The remaining candidate has a documented junction on another trail and no verified standalone arrival point for the mapped segment.

| Trail | Documented hike start | Latitude | Longitude | Distance from coordinate to nearest recorded vertex |
| --- | --- | ---: | ---: | ---: |
| 651A · `12496778` | San Giorgio in Campis area | 45.679070 | 9.866880 | 0.3 m |
| 605 · `12252749` | Spinone al Lago town hall | 45.764133 | 9.919283 | 45.1 m |

- **651A, San Giorgio loop.** The route publisher gives a start coordinate derived from the trace. It matches the first stored coordinate at the precision given by the publisher. The municipality documents the nearby church and its paved access. These sources identify the start area, with the trail publisher and catalogue sharing mapping data. [Route and coordinate](https://hikeandfork.com/it/sentieri/san-giorgio-loop/) · [Comune di Zandobbio](https://comune.zandobbio.bg.it/luoghi/1886211/chiesa-san-giorgio-campis)
- **605, Spinone al Lago loop.** CAI Bergamo describes the start at the town hall and nearby parking. The local trail guide publishes coordinates for the same start. The published town hall point is used as the hike start. The next step checks the driving endpoint and identifies any separate parking destination. [CAI Bergamo](https://www.caibergamo.it/geoportale/sentieri/605) · [Local trail guide and coordinates](https://invalcavallina.it/esperienza/spinone-al-lago-bianzano/)
- **622A, Monte Pranzà ridge.** CAI Bergamo identifies it as a branch off trail 622 beyond Cascina Flaccadori. The documented approach from Vigano San Martino begins near 375 m and reaches the junction near 1,035 m, a net climb of about 660 m before the mapped ridge segment. That approach alone exceeds the 400 m whole-hike limit. The mapped segment remains outside the confirmed shortlist pending evidence for a different complete outing. [CAI Bergamo, route 622 and the 622A junction](https://www.caibergamo.it/geoportale/sentieri/622)

The documented starts are inputs for a later routing step. Driving distance, driving time, and current access remain pending.
