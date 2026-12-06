"""Reproduce the Bergamo filter counts and evidence checks using saved inputs."""
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
import argparse
import csv
import hashlib
import json
import math
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
EVIDENCE = ROOT / "evidence"
RESULTS = ROOT / "results"
DATE = "2026-12-06"
STATION = [9.675230, 45.691017]
DEFAULT_ROAD_LIMIT_KM = Decimal("25")
DEFAULT_HIKE_LIMIT_KM = Decimal("8")
ASCENT_LIMIT_M = Decimal("400")
# Transcribed from the saved trailhead observations, in longitude/latitude order.
HEADS = {"12496778": [9.866880, 45.679070], "12252749": [9.919283, 45.764133]}
FOOT_ACCESS = "12247074"


def read(path):
    return json.loads(path.read_text())


def measurement(value):
    """Return a finite nonnegative number, preserving explicit zero."""
    if type(value) not in (int, float, str):
        return None
    try:
        number = Decimal(str(value).strip())
    except InvalidOperation:
        return None
    return number if number.is_finite() and number >= 0 else None


def limit_arguments():
    def positive_distance(value):
        distance = measurement(value)
        if distance is None or distance == 0:
            raise argparse.ArgumentTypeError("enter a positive distance in kilometres")
        return distance

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--road-limit-km", type=positive_distance, default=DEFAULT_ROAD_LIMIT_KM)
    parser.add_argument("--hike-limit-km", type=positive_distance, default=DEFAULT_HIKE_LIMIT_KM)
    return parser.parse_args()


def results_for_limits(road_limit_km, hike_limit_km):
    results = RESULTS
    if road_limit_km != DEFAULT_ROAD_LIMIT_KM:
        results /= f"{road_limit_km.normalize():f}km"
    if hike_limit_km != DEFAULT_HIKE_LIMIT_KM:
        results /= f"hike-{hike_limit_km.normalize():f}km"
    return results


def route_type(feature):
    flag = feature["properties"].get("roundtrip")
    if flag not in ("yes", "no"):
        return "missing source loop flag"
    geometry = feature.get("geometry") or {}
    lines = geometry.get("coordinates")
    if geometry.get("type") != "MultiLineString" or not lines:
        return "unusable mapped trace"
    graph = defaultdict(set)
    traversal_degree = Counter()
    for line in lines:
        if len(line) < 2:
            return "unusable mapped trace"
        vertices = [tuple(vertex[:2]) for vertex in line]
        if any(len(point) != 2 or not all(type(value) in (float, int) and math.isfinite(value)
                                          for value in point) for point in vertices):
            return "unusable mapped trace"
        for start, end in zip(vertices, vertices[1:]):
            if start != end:
                graph[start].add(end)
                graph[end].add(start)
                traversal_degree.update((start, end))
    if not graph:
        return "unusable mapped trace"
    pending = [next(iter(graph))]
    visited = set()
    while pending:
        point = pending.pop()
        if point not in visited:
            visited.add(point)
            pending.extend(graph[point] - visited)
    if len(visited) != len(graph):
        return "disconnected trace at stored vertices"
    distinct_edges = sum(map(len, graph.values())) // 2
    odd_vertices = [vertex for vertex, degree in traversal_degree.items() if degree % 2]
    # A connected graph with a cycle and even traversal degrees supports a closed
    # outing that uses every recorded edge, including a shared approach mapped twice.
    if flag == "yes":
        if distinct_edges >= len(graph) and not odd_vertices:
            return "loop"
        return "trace does not establish a complete mapped loop"
    # An open traversal can include a fully recorded detour. The two odd-degree
    # vertices must be termini so the same full outbound route can be retraced.
    if len(odd_vertices) == 2 and all(len(graph[vertex]) == 1 for vertex in odd_vertices):
        return "out-and-back"
    return "trace does not establish an outbound path between two termini"


def metres_between(first, second):
    lon1, lat1, lon2, lat2 = map(math.radians, [*first, *second])
    square = math.sin((lat2 - lat1) / 2)**2
    square += math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2)**2
    return 2 * 6_371_000 * math.asin(math.sqrt(square))


def routing():
    saved = read(EVIDENCE / "04c_routing_evidence.json")
    assert saved["origin"]["longitude_latitude"] == STATION
    assert "OSRM car" in saved["provider"]
    matrix = saved["matrix"]
    reply = matrix["response"]
    assert reply["code"] == "Ok"
    url = urlsplit(matrix["url"])
    assert url.path.startswith("/routed-car/table/v1/driving/")
    request_points = [[float(number) for number in point.split(",")]
                      for point in url.path.rsplit("/", 1)[1].split(";")]
    query = parse_qs(url.query)
    assert query["sources"] == ["0"]
    assert query["destinations"] == ["1;2"]
    assert request_points == [STATION] + [item["longitude_latitude"] for item in saved["destinations"]]
    assert len(reply["sources"]) == len(reply["distances"]) == len(reply["durations"]) == 1
    assert len(saved["destinations"]) == len(reply["destinations"]) == len(reply["distances"][0]) == len(reply["durations"][0])
    records = {}
    for i, destination in enumerate(saved["destinations"]):
        trail_id = destination["trail_id"]
        assert destination["longitude_latitude"] == HEADS[trail_id]
        snap = reply["destinations"][i]
        records[trail_id] = {
            "requested_lon_lat": HEADS[trail_id],
            "road_m": reply["distances"][0][i],
            "drive_seconds": reply["durations"][0][i],
            "destination_snap_m": snap["distance"],
            "destination_snap_lon_lat": snap["location"],
            "snapped_road": snap["name"],
            "retrieved_at": matrix["retrieved_at"],
        }
    alternate = saved["alternative_check"]
    alternate_url = urlsplit(alternate["url"])
    assert alternate_url.path.startswith("/routed-car/route/v1/driving/")
    alternate_points = [[float(number) for number in point.split(",")]
                        for point in alternate_url.path.rsplit("/", 1)[1].split(";")]
    assert alternate_points == [STATION, HEADS[alternate["trail_id"]]]
    assert alternate["response"]["code"] == "Ok"
    routes = alternate["response"]["routes"]
    result = records[alternate["trail_id"]]
    assert any((row["distance"], row["duration"]) == (result["road_m"], result["drive_seconds"])
               for row in routes)
    result["alternative_distances_m"] = [row["distance"] for row in routes]
    result["alternative_retrieved_at"] = alternate["retrieved_at"]
    return records, reply["sources"][0]["distance"]


def weather():
    saved = read(EVIDENCE / "05_weather_evidence.json")
    reply = saved["response"]
    start = saved["requested_start"]
    point = [start["longitude"], start["latitude"]]
    url_query = parse_qs(urlsplit(saved["forecast_url"]).query)
    assert [float(url_query["longitude"][0]), float(url_query["latitude"][0])] == point
    assert url_query["start_date"] == url_query["end_date"] == [DATE]
    assert point == HEADS[saved["trail_id"]]
    assert saved["forecast_date"] == DATE and reply["timezone"] == "Europe/Rome"
    daily = reply["daily"]
    assert daily["time"] == [DATE]
    hourly = reply["hourly"]
    assert hourly["time"] == [f"{DATE}T{hour:02d}:00" for hour in range(24)]
    assert all(len(values) == len(hourly["time"]) for values in hourly.values())
    grid = [reply["longitude"], reply["latitude"]]
    return {
        "trail_id": saved["trail_id"], "date": DATE, "timezone": reply["timezone"],
        "retrieved_at": saved["retrieved_at"], "requested_lon_lat": point,
        "forecast_grid_lon_lat": grid, "forecast_grid_offset_m": round(metres_between(point, grid)),
        "daily": {key: values[0] for key, values in daily.items()},
        "hourly_max_precipitation_probability_percent": max(hourly["precipitation_probability"]),
        "selected_hours": [{key: values[i] for key, values in hourly.items()} for i in [8, 10, 11, 12, 13, 14, 17]],
        "official_context": saved["official_context"],
    }


def audit_trail(trail_id, feature, routes):
    props = feature["properties"]
    row = {key: props.get(key) for key in
           ("ref", "from", "to", "cai_scale", "roundtrip", "distance", "ascent", "descent",
            "duration_forward", "issues_status", "issues_last_update", "public_page")}
    row["first_lon_lat"] = feature["geometry"]["coordinates"][0][0][:2]
    row["route_type"] = route_type(feature)
    row["road"] = routes.get(trail_id)
    if trail_id in HEADS:
        row["head_to_first_stored_vertex_m"] = round(metres_between(HEADS[trail_id], row["first_lon_lat"]), 2)
        row["head_to_nearest_stored_vertex_m"] = round(min(
            metres_between(HEADS[trail_id], vertex[:2])
            for line in feature["geometry"]["coordinates"] for vertex in line), 2)
    if trail_id == FOOT_ACCESS:
        row["saved_approach_elevations_m"] = [375, 1035]
        row["approximate_approach_net_rise_m"] = 1035 - 375
    return row


def main(road_limit_km, hike_limit_km=DEFAULT_HIKE_LIMIT_KM):
    results = results_for_limits(road_limit_km, hike_limit_km)
    road_limit_m = road_limit_km * 1000
    index = read(RAW / "trails_ids.json")
    files = {path.stem: path for path in (RAW / "downloaded_trails").glob("*.json")}
    assert files.keys() == index.keys(), "Catalogue index and files disagree"
    features = {trail_id: read(files[trail_id]) for trail_id in sorted(files)}
    assert all(item["type"] == "Feature" for item in features.values())
    print(f"Catalogue: {len(features)} rows; indexed IDs and files agree")
    routes, origin_snap = routing()
    assert set(HEADS) <= features.keys() and FOOT_ACCESS in features
    loop_check = audit_trail("12496778", features["12496778"], routes)
    assert loop_check["head_to_first_stored_vertex_m"] <= 1
    rows = {trail_id: {"trail_id": trail_id} for trail_id in features}
    counts = []

    def apply(label, reason_for_removal):
        before = len(rows)
        reasons = Counter()
        for trail_id, row in list(rows.items()):
            reason = reason_for_removal(trail_id, row, features[trail_id])
            if reason:
                reasons[reason] += 1
                row["first_removal_stage"] = label
                row["first_removal_reason"] = reason
                del rows[trail_id]
        counts.append({"filter": label, "before": before, "removed": sum(reasons.values()),
                       "remaining": len(rows), "reasons": dict(sorted(reasons.items()))})
        print(f"{label}: {len(rows)} rows; removed {sum(reasons.values())}; {dict(sorted(reasons.items()))}")

    def check_type(_trail_id, row, feature):
        route = route_type(feature)
        if route in ("loop", "out-and-back"):
            row["route_type"] = route
            return None
        return route

    def whole_distance(_trail_id, row, feature):
        distance = measurement(feature["properties"].get("distance"))
        if distance is None or distance == 0:
            return "missing or unusable mapped distance"
        row["whole_km"] = distance if row["route_type"] == "loop" else 2 * distance

    def whole_ascent(_trail_id, row, feature):
        props = feature["properties"]
        gain, loss = measurement(props.get("ascent")), measurement(props.get("descent"))
        if gain is None:
            return "missing or unusable recorded ascent"
        if row["route_type"] == "loop":
            row["whole_ascent_m"] = gain
        elif loss is None:
            return "missing or unusable outbound descent for retrace"
        else:
            row["whole_ascent_m"] = gain + loss

    def documented_head(trail_id, _row, _feature):
        if trail_id in HEADS:
            return None
        if trail_id == FOOT_ACCESS:
            return "mapped ridge junction has documented foot access only"
        return "no corroborated trailhead in saved evidence"

    ledger = list(rows.values())
    apply("CAI T or E", lambda _, row, f: "CAI difficulty outside T/E"
          if f["properties"].get("cai_scale") not in {"T", "E"} else None)
    apply("Confirmed mapped route type", check_type)
    apply("Usable whole-hike distance", whole_distance)
    apply(f"Whole-hike distance at most {hike_limit_km.normalize():f} km",
          lambda _, row, f: "whole hike exceeds distance limit" if row["whole_km"] > hike_limit_km else None)
    apply("Usable whole-hike ascent", whole_ascent)
    apply("Whole-hike ascent at most 400 m", lambda _, row, f: "whole hike exceeds ascent limit"
          if row["whole_ascent_m"] > ASCENT_LIMIT_M else None)
    apply("Documented trailhead", documented_head)
    apply("Saved station-to-trailhead car distance and time", lambda tid, _row, _f:
          "saved car distance or duration unavailable" if tid not in routes
          or measurement(routes[tid]["road_m"]) is None
          or measurement(routes[tid]["drive_seconds"]) is None else None)
    apply(f"Car route at most {road_limit_km.normalize():f} km",
          lambda tid, _row, _f: "saved car route exceeds road limit"
          if measurement(routes[tid]["road_m"]) > road_limit_m else None)
    ordered = sorted(rows, key=lambda tid: (routes[tid]["road_m"], rows[tid]["whole_km"], tid))
    assert len(ledger) == sum(stage["removed"] for stage in counts) + len(ordered)
    forecast = weather()
    print(f"Forecast coverage among eligible trails: {int(forecast['trail_id'] in rows)} of {len(rows)}; eligibility unchanged")
    audit = {tid: audit_trail(tid, features[tid], routes) for tid in (*HEADS, FOOT_ACCESS)}
    for row in ledger:
        if row["trail_id"] in audit:
            audit[row["trail_id"]]["filter_outcome"] = row
    input_paths = [*files.values(), RAW / "trails_ids.json", *EVIDENCE.iterdir(),
                   *(ROOT / name for name in ("data/README.md", "AGENTS.md", "plan.md", "request.md", "run_prompt.md"))]
    fingerprint = hashlib.sha256()
    for path in sorted(input_paths):
        fingerprint.update(str(path.relative_to(ROOT)).encode() + b"\0" + path.read_bytes() + b"\0")
    summary = {"catalogue_rows": len(features), "filters": counts, "eligible_count": len(ordered),
               "eligible_ids": ordered, "shortlist_ids": ordered[:3], "origin_snap_m": origin_snap,
               "trail_checks": audit, "forecast": forecast, "inputs_sha256": fingerprint.hexdigest()}
    results.mkdir(parents=True, exist_ok=True)
    (results / "bergamo_audit.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False, default=str) + "\n")
    with (results / "filter_ledger.csv").open("w", newline="") as out:
        writer = csv.DictWriter(out, fieldnames=["trail_id", "route_type", "whole_km", "whole_ascent_m",
                                                "first_removal_stage", "first_removal_reason"])
        writer.writeheader()
        writer.writerows(ledger)


if __name__ == "__main__":
    main(**vars(limit_arguments()))
