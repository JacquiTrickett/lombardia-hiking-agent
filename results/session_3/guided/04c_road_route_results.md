# Session 3 guided run · Road-distance results

Source: `04c_routing_evidence.json` and the saved trail records. Script: `src/04c_filter_road_routes.py`.
Routing response saved at 2026-12-04T17:28:19+01:00 using FOSSGIS OSRM car service using OpenStreetMap. [Service attribution](https://routing.openstreetmap.de/about.html) · [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · [Fix the map](https://www.openstreetmap.org/fixthemap)

The initial table supplies the fastest route according to the car profile. I also requested alternatives for the borderline result. The filter uses the unrounded routed distance and selects the fastest returned option within the cap when available. The times are routing estimates. [OSRM table documentation](https://project-osrm.org/docs/v26.6.1/http#table-service)

| Filter | Records remaining | Removed | Reason |
| --- | ---: | ---: | --- |
| Documented starts from Step 4b | 2 | — | Grade and whole-hike limits already passed |
| Usable routed destinations | 2 | 0 | Road route or routable endpoint unavailable for removed records |
| At most 25 km by road | **1** | 1 | Returned car route over the cap |
| Display limit | 1 | 0 | Eligible trails beyond the display limit |

| Trail | By road | Estimated drive | Start-to-road point gap | CAI grade | Whole hike | Ascent | Road filter |
| --- | ---: | ---: | ---: | --- | ---: | ---: | --- |
| San Giorgio loop (651A) · `12496778` | 17.40 km | 22 min | 0.3 m | T | 3.8 km | 75 m | Passes |
| Spinone al Lago loop (605) · `12252749` | 25.21 km | 34 min | 11.9 m | E | 3.6 km | 275 m | Over limit on returned route |

The station road point is on Piazzale Guglielmo Marconi, 27.7 m from the published station point. The San Giorgio road point is at the mapped start. The Spinone al Lago road point is on Via Giuseppe Verdi beside the town hall start. Parking availability and weather remain pending.
The separate Spinone route request returned 0 distinct alternative distance-and-time pairs beyond its original result.
