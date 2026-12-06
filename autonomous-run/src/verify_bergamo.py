"""Cross-check eligibility from the saved evidence, then reconcile the filter ledger."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from analyze_bergamo import DEFAULT_HIKE_LIMIT_KM, limit_arguments, results_for_limits, route_type

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
BEFORE_RUN = "8b4f317f265fbf645fbf667aa31a8e9c37f3f50bfcbd44d643189b2ebfe46e6b"


def read(relative_path):
    return json.loads((ROOT / relative_path).read_text())


def mapped(stem):
    return read(f"data/raw/downloaded_trails/{stem}.json")


def walk_route_type(record):
    """Try to construct the entire walk, keeping each recorded edge occurrence."""
    flag = record["properties"].get("roundtrip")
    geometry = record.get("geometry") or {}
    if flag not in ("yes", "no") or geometry.get("type") != "MultiLineString":
        return None

    links = defaultdict(list)
    edges = Counter()
    for line in geometry.get("coordinates") or []:
        if len(line) < 2:
            return None
        vertices = [tuple(point[:2]) for point in line]
        for start, end in zip(vertices, vertices[1:]):
            if start == end:
                continue
            # The endpoint pair and occurrence number distinguish repeated edges.
            pair = frozenset((start, end))
            edges[pair] += 1
            edge_id = (pair, edges[pair])
            links[start].append((end, edge_id))
            links[end].append((start, edge_id))
    if not edges:
        return None

    termini = {point for point, neighbours in links.items()
               if len({end for end, _ in neighbours}) == 1}
    if flag == "no":
        candidates = [point for point in termini if len(links[point]) % 2]
        if not candidates:
            return None
        start = min(candidates)
    else:
        start = next(iter(links))

    stack, walk, used = [start], [], set()
    while stack:
        point = stack[-1]
        if not links[point]:
            walk.append(stack.pop())
            continue
        end, edge_id = links[point].pop()
        if edge_id not in used:
            used.add(edge_id)
            stack.append(end)
    walked_edges = Counter(frozenset((a, b)) for a, b in zip(walk, walk[1:]))
    if walked_edges != edges:
        return None
    if flag == "yes" and walk[0] == walk[-1] and len(edges) >= len(links):
        return "loop"
    if flag == "no" and walk[0] != walk[-1] and {walk[0], walk[-1]} <= termini:
        return "out-and-back"
    return None


def verify_catalogue_walks(rows):
    grade_rows = 0
    for row in rows:
        record = mapped(row["trail_id"])
        if record["properties"].get("cai_scale") not in ("T", "E"):
            assert row["first_removal_stage"] == "CAI T or E", row["trail_id"]
            continue
        grade_rows += 1
        assert (walk_route_type(record) or "") == row["route_type"], row["trail_id"]
    print(f"Constructive walk check reproduced all {grade_rows} T/E route-type decisions", flush=True)


def verify_geometry(ledger, hike_limit_km):
    examples = {
        "4558985": "loop",  # A shared approach is recorded in both directions.
        "14458952": "trace does not establish a complete mapped loop",  # Spur recorded once.
        "14047739": "trace does not establish a complete mapped loop",  # Endpoints have a gap.
        "4225834": "trace does not establish an outbound path between two termini",
        "8042203": "trace does not establish an outbound path between two termini",
        "12483716": "disconnected trace at stored vertices",
        "3340554": "out-and-back",  # Full outbound trace includes a closed detour.
        "12247074": "out-and-back",
    }
    for trail_id, verdict in examples.items():
        assert route_type(mapped(trail_id)) == verdict, trail_id
    monte_magno = ledger["4558985"]
    assert monte_magno["whole_km"] == "6.8"
    if hike_limit_km < Decimal("6.8"):
        assert monte_magno["first_removal_reason"] == "whole hike exceeds distance limit"
    else:
        assert monte_magno["whole_ascent_m"] == "357"
        assert monte_magno["first_removal_stage"] == "Documented trailhead"
    for trail_id in ("4225834", "8042203"):
        assert ledger[trail_id]["first_removal_reason"] == examples[trail_id]
    print("Geometry regressions verified on saved traces, including Monte Magno and the branched records", flush=True)


def verify(road_limit_km, hike_limit_km=DEFAULT_HIKE_LIMIT_KM):
    results = results_for_limits(road_limit_km, hike_limit_km)
    sources = (ROOT / "evidence/trailhead_sources.md").read_text()
    assert "45.679070° N, 9.866880° E" in sources
    assert "Via Giuseppe Verdi 17" in sources and "45.764133° N, 9.919283° E" in sources
    assert "approach on foot" in sources
    saved = read("evidence/04c_routing_evidence.json")
    response = saved["matrix"]["response"]
    distances = response["distances"][0]
    durations = response["durations"][0]
    route_ids = [entry["trail_id"] for entry in saved["destinations"]]
    assert list(zip(route_ids, distances, durations)) == [
        ("12496778", 17401.6, 1332.1), ("12252749", 25210.8, 2055.6)]
    assert [row["distance"] for row in saved["alternative_check"]["response"]["routes"]] == [25210.8]
    eligible = []
    for trail_id, car_m in zip(route_ids, distances):
        record = mapped(trail_id)
        trail = record["properties"]
        assert walk_route_type(record) == "loop", trail_id
        if (trail["cai_scale"] in ("T", "E") and trail["roundtrip"] == "yes"
                and Decimal(str(trail["distance"])) <= hike_limit_km and int(trail["ascent"]) <= 400
                and Decimal(str(car_m)) <= road_limit_km * 1000):
            eligible.append(trail_id)
    san_giorgio = mapped("12496778")
    props = san_giorgio["properties"]
    assert (props["distance"], props["ascent"], props["cai_scale"]) == (3.8, 75, "T")
    assert [round(point, 5) for point in san_giorgio["geometry"]["coordinates"][0][0][:2]] == [9.86688, 45.67907]
    ridge = mapped("12247074")["properties"]
    assert ridge["roundtrip"] == "no" and ridge["cai_scale"] == "E"
    assert Decimal(str(ridge["distance"])) * 2 == Decimal("1.6")
    assert int(ridge["ascent"]) + int(ridge["descent"]) == 105

    forecast = read("evidence/05_weather_evidence.json")
    hours = forecast["response"]["hourly"]
    daily = forecast["response"]["daily"]
    assert forecast["trail_id"] == "12496778"
    assert forecast["forecast_date"] == "2026-12-06"
    assert forecast["response"]["timezone"] == "Europe/Rome"
    assert [forecast["requested_start"][axis] for axis in ("longitude", "latitude")] == saved["destinations"][0]["longitude_latitude"]
    visibility_by_time = dict(zip(hours["time"], hours["visibility"]))
    assert [visibility_by_time[f"2026-12-06T{hour:02d}:00"] for hour in (8, 11, 12, 13, 14)] == [
        6580, 28720, 20720, 5360, 2960]
    assert hours["apparent_temperature"][hours["time"].index("2026-12-06T08:00")] == -0.5
    assert daily["time"] == ["2026-12-06"] and daily["sunset"] == ["2026-12-06T16:36"]
    assert daily["temperature_2m_max"] == [8.9] and daily["precipitation_sum"] == [0]
    assert max(hours["precipitation_probability"]) == 0
    assert forecast["forecast_date"] not in next(
        entry["valid_dates"] for entry in forecast["official_context"] if "alert bulletin" in entry["source"])

    audit = json.loads((results / "bergamo_audit.json").read_text())
    assert audit["inputs_sha256"] == BEFORE_RUN
    assert eligible == audit["eligible_ids"] and eligible[:3] == audit["shortlist_ids"]
    assert audit["eligible_count"] == len(eligible)
    if results != RESULTS:
        baseline = read("results/bergamo_audit.json")
        for key in ("catalogue_rows", "origin_snap_m", "forecast", "inputs_sha256"):
            assert baseline[key] == audit[key]
        if hike_limit_km == DEFAULT_HIKE_LIMIT_KM:
            assert baseline["filters"][:-1] == audit["filters"][:-1]
        else:
            assert baseline["filters"][:3] == audit["filters"][:3]
        print("Saved inputs and filters before the changed cap match the original run", flush=True)
    with (results / "filter_ledger.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert {row["trail_id"] for row in rows} == read("data/raw/trails_ids.json").keys()
    assert len(rows) == audit["catalogue_rows"] == 1436
    assert {row["trail_id"] for row in rows if not row["first_removal_stage"]} == set(eligible)
    verify_catalogue_walks(rows)
    verify_geometry({row["trail_id"]: row for row in rows}, hike_limit_km)
    remaining = len(rows)
    for stage in audit["filters"]:
        by_reason = Counter(row["first_removal_reason"] for row in rows
                            if row["first_removal_stage"] == stage["filter"])
        assert stage["before"] == remaining and stage["reasons"] == by_reason
        assert stage["removed"] == sum(by_reason.values())
        remaining -= stage["removed"]
        assert stage["remaining"] == remaining
    assert remaining == len(eligible)

    artifacts = [results / "bergamo_audit.json", results / "filter_ledger.csv"]
    before_replay = [hashlib.sha256(path.read_bytes()).digest() for path in artifacts]
    subprocess.run([sys.executable, "-B", str(ROOT / "src/analyze_bergamo.py"),
                    "--road-limit-km", str(road_limit_km), "--hike-limit-km", str(hike_limit_km)], check=True)
    assert before_replay == [hashlib.sha256(path.read_bytes()).digest() for path in artifacts]
    print(f"Evidence-first eligible count: {len(eligible)}" + (f" ({', '.join(eligible)})" if eligible else ""),
          flush=True)
    print("Catalogue IDs, filter ledger, source checks, forecast and input fingerprint verified")
    print("Replayed outputs match byte for byte")


if __name__ == "__main__":
    verify(**vars(limit_arguments()))
