"""Screen hiking candidates and report the documented trailhead evidence."""

import json
from pathlib import Path

from trail_geometry import distance_km, mapped_start
from whole_hike import assess_whole_hike


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "downloaded_trails"
BERGAMO_STATION = (9.675230, 45.691017)
ROAD_LIMIT_KM = 25
START_EVIDENCE = {
    "12496778": (9.86688, 45.67907),
    "12252749": (9 + 55.157 / 60, 45 + 45.848 / 60),
}
ACCESS_JUNCTION = "12247074"


def _mapped_lines(record):
    return [tuple(tuple(point[:2]) for point in line)
            for line in record["geometry"]["coordinates"] if line]


def _could_be_near_station(lines):
    nearest_vertex = min(distance_km(BERGAMO_STATION, point) for line in lines for point in line)
    if nearest_vertex <= ROAD_LIMIT_KM:
        return True
    longest_segment = max(
        (distance_km(start, end) for line in lines for start, end in zip(line, line[1:])),
        default=0,
    )
    # Any point along a mapped segment is at most half its length from an endpoint.
    return nearest_vertex - longest_segment / 2 <= ROAD_LIMIT_KM


def main():
    paths = sorted(RAW.glob("*.json"))
    allowed_grade = 0
    within_hiking_limits = 0
    unresolved_hikes_nearby = 0
    reviewed = {}
    for path in paths:
        with path.open(encoding="utf-8") as file:
            record = json.load(file)
        properties = record["properties"]
        if properties.get("cai_scale") not in ("T", "E"):
            continue
        allowed_grade += 1
        totals = assess_whole_hike(properties, max_distance_km=8, max_ascent_m=400)
        lines = _mapped_lines(record)
        if totals.status == "within_limits":
            within_hiking_limits += 1
            if not lines or _could_be_near_station(lines):
                reviewed[path.stem] = record
        elif totals.status == "unconfirmed" and (not lines or _could_be_near_station(lines)):
            unresolved_hikes_nearby += 1

    if set(reviewed) != {*START_EVIDENCE, ACCESS_JUNCTION}:
        raise SystemExit(f"Candidate set changed, review the trailhead evidence: {sorted(reviewed)}")

    print("# Session 3 guided run · Trailhead verification")
    print()
    print("Source: `data/raw/downloaded_trails/` and the linked trail guides. "
          "Script: `src/04b_verify_trailheads.py`.")
    print()
    print("## Which trails were checked")
    print()
    print("| Screen | Records remaining | Removed | Reason |")
    print("| --- | ---: | ---: | --- |")
    print(f"| Full catalogue | {len(paths):,} | — | Saved source records |")
    print(f"| CAI T or E | {allowed_grade:,} | {len(paths) - allowed_grade:,} | Grade outside the request |")
    print(f"| Whole-hike limits checkable and met in catalogue | {within_hiking_limits:,} | "
          f"{allowed_grade - within_hiking_limits:,} | Over a hike limit or unconfirmed totals |")
    print(f"| Could be within the road limit | {len(reviewed):,} | "
          f"{within_hiking_limits - len(reviewed):,} | Even the mapped straight-line lower bound exceeds "
          f"{ROAD_LIMIT_KM:g} km |")
    print()
    print("The geographical screen uses the distance to the closest stored vertex minus half the "
          "longest mapped segment. This is a conservative lower bound for a start on the mapped route. "
          "It is not a road distance. An off-route parking point is a separate destination. "
          f"{unresolved_hikes_nearby:,} geometrically plausible records also have unconfirmed whole-hike "
          "totals and remain a secondary pool. This pass verified the starts of the candidates "
          "whose hiking totals had already passed.")
    print()
    recovered = sum(mapped_start(reviewed[trail_id]) is None for trail_id in START_EVIDENCE)
    print(f"**{len(START_EVIDENCE)} of {len(reviewed)} candidates have documented hike-start coordinates.** "
          f"{recovered} were recovered after the original ordered-segment check. "
          "The remaining candidate has a documented junction on another trail and no verified "
          "standalone arrival point for the mapped segment.")
    print()
    print("| Trail | Documented hike start | Latitude | Longitude | Distance from coordinate to nearest recorded vertex |")
    print("| --- | --- | ---: | ---: | ---: |")
    for trail_id, point in START_EVIDENCE.items():
        record = reviewed[trail_id]
        gap = min(distance_km(point, vertex) for line in _mapped_lines(record) for vertex in line)
        print(f"| {record['properties']['ref']} · `{trail_id}` | "
              f"{'San Giorgio in Campis area' if trail_id == '12496778' else 'Spinone al Lago town hall'} "
              f"| {point[1]:.6f} | {point[0]:.6f} | {gap * 1000:.1f} m |")
    print()
    print("- **651A, San Giorgio loop.** The route publisher gives a start coordinate derived "
          "from the trace. It matches the first stored coordinate at the precision given by the publisher. "
          "The municipality documents the nearby church and its paved access. These sources identify "
          "the start area, with the trail publisher and catalogue sharing mapping data. "
          "[Route and coordinate](https://hikeandfork.com/it/sentieri/san-giorgio-loop/) · "
          "[Comune di Zandobbio](https://comune.zandobbio.bg.it/luoghi/1886211/chiesa-san-giorgio-campis)")
    print("- **605, Spinone al Lago loop.** CAI Bergamo describes the start at the town hall "
          "and nearby parking. The local trail guide publishes coordinates for the same start. "
          "The published town hall point is used as the hike start. The next step checks the driving "
          "endpoint and identifies any separate parking destination. "
          "[CAI Bergamo](https://www.caibergamo.it/geoportale/sentieri/605) · "
          "[Local trail guide and coordinates](https://invalcavallina.it/esperienza/spinone-al-lago-bianzano/)")
    print("- **622A, Monte Pranzà ridge.** CAI Bergamo identifies it as a branch off trail 622 "
          "beyond Cascina Flaccadori. The documented approach from Vigano San Martino begins "
          "near 375 m and reaches the junction near 1,035 m, a net climb of about 660 m before the "
          "mapped ridge segment. That approach alone exceeds the 400 m whole-hike limit. "
          "The mapped segment remains outside the confirmed shortlist pending evidence for a different "
          "complete outing. [CAI Bergamo, route 622 and the 622A junction]"
          "(https://www.caibergamo.it/geoportale/sentieri/622)")
    print()
    print("The documented starts are inputs for a later routing step. Driving distance, "
          "driving time, and current access remain pending.")


if __name__ == "__main__":
    main()
