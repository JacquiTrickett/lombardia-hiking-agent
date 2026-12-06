# Bergamo request handoff

- Activity: ordinary hiking, CAI grades T or E.
- Date: 6 December 2026, Europe/Rome.
- Driving origin: Bergamo railway station.
- Original maximum driving distance: 25 km by road from the station to a documented trailhead.
- Maximum hiking distance: 8 km for the whole hike, including any return.
- Maximum cumulative ascent: 400 m for the whole hike, including any return.
- Use inclusive limits. Count all confirmed matches within the saved driving evidence before showing up to three hikes, ordered by driving distance.
- Use `results/session_3/guided/04c_routing_evidence.json` for driving and `results/session_3/guided/05_weather_evidence.json` for weather, with the matching raw trail records. Apply forecast advice only to a matching trail and date. Report weather as unknown when coverage is missing.

When resuming this request, apply the user's stated change and retain the other settings. Use the existing `src/07_hiking_agent.py` search with the recovered request settings and the saved evidence above.
