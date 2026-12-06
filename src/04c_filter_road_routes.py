"""Reproduce the Bergamo driving filter from saved public routing responses."""

import json
from pathlib import Path

from saved_routes import read_saved_drives
from trail_geometry import distance_km
from whole_hike import assess_whole_hike


ROOT = Path(__file__).resolve().parents[1]
GUIDED = ROOT / "results" / "session_3" / "guided"
RAW = ROOT / "data" / "raw" / "downloaded_trails"
ROAD_LIMIT_M = 25_000
HIKING_LIMITS = {"max_distance_km": 8, "max_ascent_m": 400}
DISPLAY_LIMIT = 3


def main():
    evidence = json.loads((GUIDED / "04c_routing_evidence.json").read_text(encoding="utf-8"))
    matrix = evidence["matrix"]["response"]
    retry = evidence["alternative_check"]
    alternatives = retry["response"]
    drives, unresolved = read_saved_drives(evidence, ROAD_LIMIT_M)
    [origin] = matrix["sources"]
    [distances] = matrix["distances"]
    [durations] = matrix["durations"]
    rows = []
    for drive in drives:
        trail = drive.trail
        trail_id = trail["trail_id"]
        record = json.loads((RAW / f"{trail_id}.json").read_text(encoding="utf-8"))
        properties = record["properties"]
        assessment = assess_whole_hike(properties, **HIKING_LIMITS)
        if assessment.status != "within_limits" or properties["cai_scale"] not in ("T", "E"):
            raise SystemExit(f"Saved hiking inputs changed for {trail_id}.")

        rows.append((drive.metres, drive.seconds, trail, drive.road_end, properties["cai_scale"],
                     assessment.scenarios[0]))

    rows.sort(key=lambda row: (row[0], row[2]["trail_id"]))
    eligible = [row for row in rows if row[0] <= ROAD_LIMIT_M]
    shown = eligible[:DISPLAY_LIMIT]
    print("# Session 3 guided run · Road-distance results")
    print()
    print("Source: `04c_routing_evidence.json` and the saved trail records. "
          "Script: `src/04c_filter_road_routes.py`.")
    print(f"Routing response saved at {evidence['matrix']['retrieved_at']} "
          f"using {evidence['provider']}. "
          "[Service attribution](https://routing.openstreetmap.de/about.html) · "
          "[OpenStreetMap contributors](https://www.openstreetmap.org/copyright) · "
          "[Fix the map](https://www.openstreetmap.org/fixthemap)")
    print()
    print("The initial table supplies the fastest route according to the car profile. "
          "I also requested alternatives for the borderline result. The filter uses the unrounded "
          "routed distance and selects the fastest returned option within the cap when available. "
          "The times are routing estimates. [OSRM table documentation]"
          "(https://project-osrm.org/docs/v26.6.1/http#table-service)")
    print()
    print("| Filter | Records remaining | Removed | Reason |")
    print("| --- | ---: | ---: | --- |")
    print(f"| Documented starts from Step 4b | {len(evidence['destinations'])} | — | "
          "Grade and whole-hike limits already passed |")
    print(f"| Usable routed destinations | {len(rows)} | {len(evidence['destinations']) - len(rows)} | "
          "Road route or routable endpoint unavailable for removed records |")
    print(f"| At most {ROAD_LIMIT_M / 1000:g} km by road | **{len(eligible)}** | "
          f"{len(rows) - len(eligible)} | Returned car route over the cap |")
    print(f"| Display limit | {len(shown)} | {len(eligible) - len(shown)} | "
          "Eligible trails beyond the display limit |")
    print()
    print("| Trail | By road | Estimated drive | Start-to-road point gap | CAI grade | Whole hike | Ascent | Road filter |")
    print("| --- | ---: | ---: | ---: | --- | ---: | ---: | --- |")
    for metres, seconds, trail, road_end, grade, totals in rows:
        verdict = "Passes" if metres <= ROAD_LIMIT_M else "Over limit on returned route"
        print(f"| {trail['name']} · `{trail['trail_id']}` | {metres / 1000:.2f} km | "
              f"{round(seconds / 60)} min | {road_end['distance']:.1f} m | {grade} | "
              f"{totals.distance_km:g} km | {totals.ascent_m:g} m | {verdict} |")
    for trail in unresolved:
        direct = distance_km(evidence["origin"]["longitude_latitude"], trail["longitude_latitude"])
        print(f"\n- {trail['name']}: {direct:.2f} km straight-line to the documented start. "
              "Driving evidence is unavailable. This trail remains unconfirmed.")
    print()
    print(f"The station road point is on {origin['name']}, {origin['distance']:.1f} m from "
          "the published station point. The San Giorgio road point is at the mapped start. The "
          "Spinone al Lago road point is on Via Giuseppe Verdi beside the town hall start. "
          "Parking availability and weather remain pending.")
    returned = {(route["distance"], route["duration"]) for route in alternatives["routes"]}
    position = next(i for i, trail in enumerate(evidence["destinations"])
                    if trail["trail_id"] == retry["trail_id"])
    original = (distances[position], durations[position])
    different = returned - {original}
    print(f"The separate Spinone route request returned {len(different)} distinct alternative "
          "distance-and-time pairs beyond its original result.")


if __name__ == "__main__":
    main()
