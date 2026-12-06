"""Find hikes using saved evidence or fresh driving routes and forecasts."""

import argparse
from datetime import date
import json
import math
from pathlib import Path

from difficulty import GRADE_LABELS, resolve_difficulty
from saved_routes import read_saved_drives
from whole_hike import assess_whole_hike


ROOT = Path(__file__).resolve().parents[1]
SAVED = ROOT / "results/session_3/guided"
RAW = ROOT / "data/raw/downloaded_trails"
ACTIVITY_NAMES = {"hiking": "Ordinary hiking", "ferrata": "Via ferrata"}
DISPLAY_LIMIT = 3


def _read(file):
    return json.loads(file.read_text(encoding="utf-8"))


def _limit(value):
    number = float(value)
    if not math.isfinite(number) or number < 0:
        raise argparse.ArgumentTypeError("Enter a finite, non-negative limit.")
    return number


def _args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--activity", action="append", default=[],
                        choices=("hiking", "ferrata", "snowshoeing", "cycling"),
                        help="Repeat to select more than one activity.")
    parser.add_argument("--difficulty", action="append", default=[],
                        help="Repeat for each hiking preference, such as easy, E, or 2/10.")
    parser.add_argument("--ferrata-grade", action="append", default=[])
    parser.add_argument("--ferrata-ready", action="store_true",
                        help="User has explicitly confirmed participation, experience, and equipment.")
    parser.add_argument("--origin")
    parser.add_argument("--date", type=date.fromisoformat, help="Local date in YYYY-MM-DD format.")
    parser.add_argument("--road-km", type=_limit)
    parser.add_argument("--hike-km", type=_limit)
    parser.add_argument("--ascent-m", type=_limit)
    routing = parser.add_mutually_exclusive_group()
    routing.add_argument("--evidence-dir", type=Path,
                         help="Use the documented saved Lecco snapshot instead of Bergamo evidence.")
    routing.add_argument("--live-routing", action="store_true", default=argparse.SUPPRESS,
                         help="Request and save a fresh car route table for the documented Bergamo trailheads.")
    routing.add_argument("--live", dest="live_trip", action="store_true", default=argparse.SUPPRESS,
                         help="Get fresh car routes and dated forecasts for the shortlisted hikes.")
    parser.add_argument("--origin-coordinates", nargs=2, metavar=("LONGITUDE", "LATITUDE"),
                        default=argparse.SUPPRESS, help="Map pin for a live driving origin, in decimal degrees.")
    parser.add_argument("--same-path-return", action="store_true",
                        help="Explicit itinerary: mapped trailhead to recorded endpoint and back.")
    args = parser.parse_args()
    if getattr(args, "live_trip", False):
        args.live_routing = True
    if hasattr(args, "origin_coordinates") and not getattr(args, "live_routing", False):
        parser.error("--origin-coordinates requires --live or --live-routing.")
    return args


def _show_activity(activity, grades, candidates, args, forecast, slots):
    print(f"\n## {ACTIVITY_NAMES[activity]}")
    labels = [f"{GRADE_LABELS[grade]} (CAI {grade})" if grade in GRADE_LABELS else grade
              for grade in grades]
    print(f"Selected grades: {', '.join(labels)}.")

    graded = [(drive, record) for drive, record in candidates if record.get("cai_scale") in grades]
    source = "live" if getattr(args, "live_routing", False) else "saved"
    print(f"Grade filter: {len(graded)} of {len(candidates)} {source} driving destinations match.")
    within_hike = []
    unconfirmed = 0
    for drive, record in graded:
        assessment = assess_whole_hike(
            record, max_distance_km=args.hike_km, max_ascent_m=args.ascent_m
        )
        if assessment.status == "within_limits":
            within_hike.append((drive, record, assessment.scenarios[0]))
        elif assessment.status == "unconfirmed":
            unconfirmed += 1
    over = len(graded) - len(within_hike) - unconfirmed
    print(f"Whole-hike limits: {len(within_hike)} remain, {over} exceed a limit, "
          f"and {unconfirmed} are unconfirmed.")
    eligible = [(drive, record, totals) for drive, record, totals in within_hike
                if drive.metres <= args.road_km * 1000]
    print(f"Road limit: {len(eligible)} remain, "
          f"{len(within_hike) - len(eligible)} exceed the road cap.")
    print(f"Confirmed matches before shortlisting: {len(eligible)}.")

    eligible.sort(key=lambda item: (item[0].metres, item[2].distance_km, item[0].trail["trail_id"]))
    shown = eligible[:slots]
    live_trip = getattr(args, "live_trip", False)
    live_forecasts = {}
    if live_trip and shown:
        from live_weather import request_forecasts

        try:
            live_forecasts = request_forecasts([drive.trail for drive, _, _ in shown],
                                              args.date, ROOT / "results/live-weather")
        except (ValueError, OSError) as error:
            print(f"Live forecast unavailable: {error}")
    for drive, record, totals in shown:
        trail_id = drive.trail["trail_id"]
        if live_trip:
            weather = live_forecasts.get(trail_id, "Weather: unknown.")
        else:
            available = forecast["trail_id"] == trail_id and forecast["forecast_date"] == args.date.isoformat()
            weather = "Weather: saved point forecast available." if available else "Weather: unknown."
        print(f"- {drive.trail['name']} · CAI {record['cai_scale']} · "
              f"{drive.metres / 1000:.2f} km by road, about {round(drive.seconds / 60)} min · "
              f"{totals.distance_km:g} km whole hike, {totals.ascent_m:g} m ascent. {weather}")
    return slots - len(shown)


def _live_drives(args, evidence):
    from live_routes import coordinates, request_drives

    if hasattr(args, "origin_coordinates"):
        origin = {"name": args.origin or "Provided map pin",
                  "longitude_latitude": coordinates(args.origin_coordinates)}
    elif args.origin.strip().casefold() == evidence["origin"]["name"].casefold():
        origin = evidence["origin"]
    elif args.origin.strip().casefold() == "lecco railway station":
        origin = {"name": "Via Sassi road point near Lecco railway station",
                  "longitude_latitude": [9.392580, 45.855744]}
    else:
        raise ValueError("Please provide a map pin for that origin with --origin-coordinates LONGITUDE LATITUDE.")

    destinations = evidence["destinations"]
    print(f"Live driving origin: {origin['name']} ({', '.join(map(str, origin['longitude_latitude']))}).")
    print(f"Live routing coverage: {len(destinations)} directly documented trailheads. "
          "Times are car-profile estimates for the retrieved routes.")
    drives, unresolved = request_drives(origin, destinations, args.road_km * 1000,
                                       ROOT / "results/live-routing")
    print(f"Live driving destinations: {len(drives)} usable, {len(unresolved)} unconfirmed.")
    for trail in unresolved:
        print(f"Road eligibility unconfirmed for {trail['name']} (no usable route to the documented trailhead).")
    return drives


def main():
    args = _args()
    selection = resolve_difficulty(
        args.activity, args.difficulty, args.ferrata_grade, ferrata_ready=args.ferrata_ready
    )
    for message in selection.messages:
        print(message)
    if not selection.grades:
        return

    live = getattr(args, "live_routing", False)
    inputs = {
        "starting location": args.origin or getattr(args, "origin_coordinates", None),
        "date": args.date,
        "maximum driving distance": args.road_km,
        "maximum whole-hike distance": args.hike_km,
        "maximum whole-hike ascent": args.ascent_m,
    }
    missing = [label for label, value in inputs.items() if value is None]
    if missing:
        print(f"Please provide the {', '.join(missing)}.")
        return

    if args.evidence_dir is not None:
        from lecco_saved_search import run
        run(args, selection)
        return

    evidence = _read(SAVED / "04c_routing_evidence.json")
    if live:
        try:
            drives = _live_drives(args, evidence)
        except ValueError as error:
            print(f"Road eligibility is unconfirmed. {error}")
            return
        except OSError as error:
            print(f"Road eligibility is unconfirmed. Could not retrieve or save fresh car routes: {error}.")
            return
    else:
        if args.origin.strip().casefold() != evidence["origin"]["name"].casefold():
            print("Saved driving routes start at Bergamo railway station. "
                  "Road eligibility from your requested starting location is unconfirmed.")
            return
        drives, unresolved = read_saved_drives(evidence, args.road_km * 1000)
        print(f"Saved driving destinations: {len(drives)} usable, {len(unresolved)} unconfirmed. "
              "The results are limited to this routing evidence.")
    candidates = [
        (drive, _read(RAW / f"{drive.trail['trail_id']}.json")["properties"]) for drive in drives
    ]
    forecast = None if getattr(args, "live_trip", False) else _read(SAVED / "05_weather_evidence.json")
    slots = DISPLAY_LIMIT
    for activity, grades in selection.grades.items():
        slots = _show_activity(activity, grades, candidates, args, forecast, slots)


if __name__ == "__main__":
    main()
