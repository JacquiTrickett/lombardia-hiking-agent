"""Reconcile the archived guided run with the autonomous run using local files."""
from collections import Counter
import csv
import json
from pathlib import Path
import runpy
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
GUIDED_ROOT = ROOT.parent
GUIDED_RESULTS = GUIDED_ROOT / "results/session_3/guided"
GUIDED_SRC = GUIDED_ROOT / "src"
RESULTS = ROOT / "results"
sys.dont_write_bytecode = True


def read(path):
    return json.loads(path.read_text())


def file_check(left, right):
    assert left.read_bytes() == right.read_bytes(), f"Input differs: {left} vs {right}"


def main():
    file_check(GUIDED_RESULTS / "request.md", ROOT / "request.md")
    for filename in ("04c_routing_evidence.json", "05_weather_evidence.json"):
        file_check(GUIDED_RESULTS / filename, ROOT / "evidence" / filename)
    guided_raw = GUIDED_ROOT / "data/raw"
    auto_raw = ROOT / "data/raw"
    file_check(guided_raw / "trails_ids.json", auto_raw / "trails_ids.json")
    files = sorted((guided_raw / "downloaded_trails").glob("*.json"))
    assert {path.name for path in files} == {path.name for path in (auto_raw / "downloaded_trails").glob("*.json")}
    for path in files:
        file_check(path, auto_raw / "downloaded_trails" / path.name)
    print(f"Matched {len(files):,} catalogue rows and the request, routing and forecast files byte for byte.")

    steps = {
        "04_filter_guided_bergamo.py": "04_filter_results.md",
        "04b_verify_trailheads.py": "04b_trailhead_verification.md",
        "04c_filter_road_routes.py": "04c_road_route_results.md",
        "05_report_weather.py": "05_weather_assessment.md",
    }
    for script, report in steps.items():
        result = subprocess.check_output([sys.executable, "-B", str(GUIDED_SRC / script)])
        assert result == (GUIDED_RESULTS / report).read_bytes(), f"Archived guided output differs: {report}"
        print(f"Reproduced {report} with {script}.")

    sys.path.insert(0, str(GUIDED_SRC))
    from whole_hike import assess_whole_hike
    geographic_screen = runpy.run_path(str(GUIDED_SRC / "04b_verify_trailheads.py"))
    mapped_lines = geographic_screen["_mapped_lines"]
    could_be_near_station = geographic_screen["_could_be_near_station"]
    guided_hiking_passes = set()
    guided_geographic_passes = set()
    for path in files:
        record = read(path)
        fields = record["properties"]
        if fields["cai_scale"] not in ("T", "E"):
            continue
        if assess_whole_hike(fields, max_distance_km=8, max_ascent_m=400).status != "within_limits":
            continue
        guided_hiking_passes.add(path.stem)
        lines = mapped_lines(record)
        if not lines or could_be_near_station(lines):
            guided_geographic_passes.add(path.stem)
    print(f"Guided hiking filters leave {len(guided_hiking_passes)} rows; "
          f"the geographic screen leaves {len(guided_geographic_passes)}, "
          f"removing {len(guided_hiking_passes - guided_geographic_passes)} whose lower bound exceeds the road cap.")

    with (RESULTS / "filter_ledger.csv").open(newline="") as stream:
        ledger = {row["trail_id"]: row for row in csv.DictReader(stream)}
    assert ledger.keys() == {path.stem for path in files}
    access_stages = {"", "Documented trailhead", "Saved station-to-trailhead car distance and time", "Car route at most 25 km"}
    auto_hiking_passes = {trail_id for trail_id, row in ledger.items() if row["first_removal_stage"] in access_stages}
    guided_only = guided_hiking_passes - auto_hiking_passes
    reasons = Counter(ledger[trail_id]["first_removal_reason"] for trail_id in guided_only)
    print(f"Autonomous hiking filters leave {len(auto_hiking_passes)} rows; "
          f"{len(guided_only)} guided hiking passes drop from the common pool: {dict(reasons)}.")
    assert guided_geographic_passes <= auto_hiking_passes
    print(f"Every geographically plausible guided hiking pass also passes autonomous hiking filters "
          f"({len(guided_geographic_passes)} rows).")

    routing = read(GUIDED_RESULTS / "04c_routing_evidence.json")
    destinations = routing["destinations"]
    response = routing["matrix"]["response"]
    road_options = {
        site["trail_id"]: [(distance, duration)]
        for site, distance, duration in zip(destinations, response["distances"][0],
                                            response["durations"][0], strict=True)
    }
    retry = routing["alternative_check"]
    road_options[retry["trail_id"]].extend((route["distance"], route["duration"])
                                          for route in retry["response"]["routes"])
    guided_eligible = [trail_id for trail_id, options in road_options.items()
                       if trail_id in guided_geographic_passes and any(distance <= 25_000 for distance, _ in options)]
    auto = read(RESULTS / "bergamo_audit.json")
    assert guided_eligible == auto["eligible_ids"] and len(guided_eligible) == auto["eligible_count"]
    print(f"Both confirmed road counts: {len(guided_eligible)} row(s), {', '.join(guided_eligible)}; "
          "the other saved road destination exceeds the cap on every supplied option.")
    report = {
        "identical_catalogue_rows": len(files), "guided_reports_reproduced": list(steps.values()),
        "guided_hiking_passes": len(guided_hiking_passes), "autonomous_hiking_passes": len(auto_hiking_passes),
        "guided_hiking_passes_outside_geographic_screen": len(guided_hiking_passes - guided_geographic_passes),
        "guided_geographic_pass_ids": sorted(guided_geographic_passes),
        "guided_only_hiking_passes": [{"id": trail_id, "autonomous_reason": ledger[trail_id]["first_removal_reason"]}
                                      for trail_id in sorted(guided_only)],
        "guided_only_hiking_passes_by_reason": dict(reasons),
        "autonomous_only_hiking_pass_ids": sorted(auto_hiking_passes - guided_hiking_passes),
        "road_options_m_and_s": road_options, "guided_eligible_ids": guided_eligible,
        "autonomous_eligible_ids": auto["eligible_ids"],
    }
    (RESULTS / "comparison_audit.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
