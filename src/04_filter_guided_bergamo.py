"""Run the approved trail filters for the guided Bergamo request."""

import json
from dataclasses import dataclass
from pathlib import Path

from trail_geometry import distance_km, mapped_start
from whole_hike import WholeHikeAssessment, assess_whole_hike


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "downloaded_trails"
BERGAMO_STATION = (9.675230, 45.691017)
MAX_PROXIMITY_KM = 25
MAX_DISTANCE_KM = 8
MAX_ASCENT_M = 400
ALLOWED_GRADES = ("T", "E")
DISPLAY_LIMIT = 3


@dataclass(frozen=True)
class LocatedTrail:
    trail_id: int
    properties: dict
    start: tuple[float, float]
    proximity_km: float


def _text(value):
    return " ".join(value.split()).replace("|", "｜") if isinstance(value, str) else ""


def _route_name(properties):
    name = properties.get("name")
    if isinstance(name, dict):
        name = name.get("it")
    return _text(name) or " → ".join(filter(None, map(_text, (
        properties.get("from"), properties.get("to"),
    ))))


def _sort_key(item):
    trail, _ = item
    return trail.proximity_km, trail.trail_id


def _print_trail(trail, result: WholeHikeAssessment):
    properties = trail.properties
    longitude, latitude = trail.start
    conditional = result.status != "within_limits"
    scenarios = result.secondary_options if conditional else result.scenarios
    for totals in scenarios:
        distance = f"{totals.distance_km:g} km"
        ascent = "Unknown" if totals.ascent_m is None else f"{totals.ascent_m:g} m"
        route_type = f"If confirmed as {totals.route_type}" if conditional else totals.route_type
        print(f"| `{trail.trail_id}` | {_route_name(properties)} | {_text(properties['from'])} "
              f"({latitude:.6f}, {longitude:.6f}) | {trail.proximity_km:.2f} km | "
              f"{properties['cai_scale']} | {route_type} | {distance} | {ascent} | "
              f"{_text(properties.get('issues_status')) or 'Unknown'} |")


def _print_table(rows):
    print("| Trail file ID | Trail | Mapped start (lat, lon) | From station | CAI grade | Scenario | Whole-hike length | Whole-hike ascent | Saved passability |")
    print("| --- | --- | --- | ---: | --- | --- | ---: | ---: | --- |")
    for trail, result in rows:
        _print_trail(trail, result)


def main():
    paths = sorted(RAW.glob("*.json"))
    located = []
    for path in paths:
        with path.open(encoding="utf-8") as file:
            record = json.load(file)
        start = mapped_start(record)
        if start is not None:
            located.append(LocatedTrail(
                int(path.stem), record["properties"], start, distance_km(BERGAMO_STATION, start)
            ))

    nearby = [trail for trail in located if trail.proximity_km <= MAX_PROXIMITY_KM]
    grades = [trail for trail in nearby if trail.properties.get("cai_scale") in ALLOWED_GRADES]
    assessed = [
        (trail, assess_whole_hike(
            trail.properties, max_distance_km=MAX_DISTANCE_KM, max_ascent_m=MAX_ASCENT_M
        ))
        for trail in grades
    ]
    confirmed = sorted(
        (item for item in assessed if item[1].status == "within_limits"), key=_sort_key
    )
    secondary = sorted((item for item in assessed if item[1].secondary_options), key=_sort_key)
    over_limit = sum(result.status == "over_limit" for _, result in assessed)
    unconfirmed = len(assessed) - len(confirmed) - over_limit
    shown = confirmed[:DISPLAY_LIMIT]
    secondary_shown = secondary[:DISPLAY_LIMIT - len(shown)]

    print("# Session 3 guided run · Bergamo trail filters")
    print()
    print("Source: `data/raw/downloaded_trails/`. Script: `src/04_filter_guided_bergamo.py`.")
    print("Request: `results/session_3/guided/request.md`.")
    print()
    longitude, latitude = BERGAMO_STATION
    print(f"Bergamo railway station is fixed at {latitude:.6f}° N, {longitude:.6f}° E. "
          "[Visit Bergamo station map](https://www.visitbergamo.net/en/oggetto/bathroom-train-station/)")
    print("The snapshot supplies starting-place names and mapped coordinates. This run uses the first "
          "mapped coordinate where a starting place is named and the segment endpoints match "
          "exactly in stored order. "
          "Proximity represents straight-line distance to that mapped start. The calculation uses "
          "unrounded values, with trail file ID as the tie-break.")
    print()
    print("## Filter counts")
    print()
    print("| Filter | Records remaining | Records removed at this step | Reason |")
    print("| --- | ---: | ---: | --- |")
    print(f"| Original trail records | {len(paths):,} | — | Full snapshot |")
    print(f"| Establish mapped start | {len(located):,} | {len(paths) - len(located):,} | "
          "Start is unconfirmed under the named-start and ordered-geometry rule |")
    print(f"| Start within {MAX_PROXIMITY_KM:g} km of station | {len(nearby):,} | "
          f"{len(located) - len(nearby):,} | Outside the radius |")
    print(f"| CAI grade T or E | {len(grades):,} | {len(nearby) - len(grades):,} | "
          "Recorded grade outside the allowed set |")
    print(f"| Whole hike within {MAX_DISTANCE_KM:g} km and {MAX_ASCENT_M:g} m | "
          f"**{len(confirmed):,}** | {len(assessed) - len(confirmed):,} | "
          f"{over_limit:,} over a whole-hike limit and {unconfirmed:,} unconfirmed |")
    print(f"| Display limit | {len(shown):,} | {len(confirmed) - len(shown):,} | "
          "Eligible trails beyond the display limit |")
    print()
    print("## Confirmed matches shown")
    print()
    if shown:
        _print_table(shown)
    else:
        print("No confirmed matches.")
    print()
    print("## Secondary options")
    print()
    print(f"{len(secondary):,} trails have at least one conditional scenario with a known distance "
          "and no known whole-hike limit violation. They contribute zero to the eligible count.")
    if secondary_shown:
        print()
        _print_table(secondary_shown)
    else:
        print("The confirmed shortlist fills the display allowance.")
    print()
    print("Passability labels come from the saved trail records. Weather and current conditions "
          "are pending further evidence.")


if __name__ == "__main__":
    main()
