"""Recalculate the three Bergamo scenario outcomes directly from fixed evidence."""

import json
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GUIDED = ROOT / "results/session_3/guided"
AUTONOMOUS = ROOT / "autonomous-run"
CASES = (
    ("25 km drive, 8 km hike", "25", "8", ""),
    ("26 km drive, 8 km hike", "26", "8", "26km"),
    ("25 km drive, 3.7 km hike", "25", "3.7", "hike-3.7km"),
)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), parse_float=Decimal)


def main():
    for name in ("04c_routing_evidence.json", "05_weather_evidence.json"):
        assert (GUIDED / name).read_bytes() == (AUTONOMOUS / "evidence" / name).read_bytes()
    assert (GUIDED / "request.md").read_bytes() == (AUTONOMOUS / "request.md").read_bytes()
    routes = read(GUIDED / "04c_routing_evidence.json")
    forecast = read(GUIDED / "05_weather_evidence.json")
    matrix = routes["matrix"]["response"]
    assert routes["origin"]["name"] == "Bergamo railway station" and matrix["code"] == "Ok"
    assert forecast["forecast_date"] == "2026-12-06"
    assert forecast["response"]["timezone"] == "Europe/Rome"
    assert forecast["response"]["daily"]["time"] == [forecast["forecast_date"]]

    [drives] = matrix["distances"]
    candidates = []
    for destination, road_m in zip(routes["destinations"], drives, strict=True):
        trail_id = destination["trail_id"]
        path = Path("data/raw/downloaded_trails") / f"{trail_id}.json"
        assert (ROOT / path).read_bytes() == (AUTONOMOUS / path).read_bytes()
        properties = read(ROOT / path)["properties"]
        # Step 4b verified the documented starts of these mapped loops.
        assert properties["roundtrip"] == "yes"
        assert properties["cai_scale"] in ("T", "E") and 0 <= properties["ascent"] <= 400
        candidates.append((road_m, properties["distance"], trail_id, destination["name"], properties))
    candidates.sort()
    assert forecast["trail_id"] in {candidate[2] for candidate in candidates}

    print("# Session 4 · Bergamo test results")
    print()
    print("Script: `src/06_verify_bergamo_scenarios.py`. The checks use the saved "
          "driving responses, documented trailheads, raw trail measurements, and forecast.")
    print()
    print("| Candidate | Drive (km) | Whole hike (km) | Ascent (m) | CAI grade | Saved forecast |")
    print("| --- | ---: | ---: | ---: | --- | --- |")
    for metres, length, trail_id, name, properties in candidates:
        coverage = "Available" if trail_id == forecast["trail_id"] else "Unknown"
        print(f"| {name} | {metres / 1000:g} | {length:g} | {properties['ascent']} | "
              f"{properties['cai_scale']} | {coverage} |")
    print()
    print("| Case | Recalculated count | Saved count | Eligible hikes in order | Verdict |")
    print("| --- | ---: | ---: | --- | --- |")
    fingerprints = set()
    for label, road_limit, hike_limit, directory in CASES:
        result = AUTONOMOUS / "results" / directory / "bergamo_audit.json"
        audit = read(result)
        fingerprints.add(audit["inputs_sha256"])
        expected = [entry for entry in candidates if entry[0] <= Decimal(road_limit) * 1000
                    and entry[1] <= Decimal(hike_limit)]
        expected_ids = [entry[2] for entry in expected]
        assert audit["eligible_ids"] == expected_ids and audit["shortlist_ids"] == expected_ids[:3]
        assert audit["eligible_count"] == len(expected_ids)
        filters = {item["filter"]: item for item in audit["filters"]}
        assert filters[f"Car route at most {road_limit} km"]["remaining"] == len(expected_ids)
        assert f"Whole-hike distance at most {hike_limit} km" in filters
        assert {"CAI T or E", "Whole-hike ascent at most 400 m"} <= filters.keys()
        names = ", ".join(entry[3] for entry in expected) or "None"
        print(f"| {label} | {len(expected_ids)} | {audit['eligible_count']} | {names} | Pass |")
    assert len(fingerprints) == 1
    print()
    print("The approved request and the copied driving and forecast inputs matched byte for byte. "
          "The calculation verifies results within the supplied routing evidence.")


if __name__ == "__main__":
    main()
