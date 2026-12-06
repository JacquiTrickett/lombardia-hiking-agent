"""Audit the documented Lecco snapshot; called by 07_hiking_agent.py.

No live requests, inferred connectors, coordinate elevations, or loop flags are used.
"""

from collections import Counter, defaultdict
import json
from pathlib import Path

from trail_geometry import distance_km


ROOT = Path(__file__).resolve().parents[1]


def run(args, selection):
    evidence = args.evidence_dir.resolve()
    expected = ROOT / "results/session_4/lecco-origin/evidence"
    if evidence != expected or args.origin.casefold() != "lecco railway station":
        raise ValueError("This adapter supports only the documented Lecco station snapshot.")
    if not args.same_path_return:
        raise ValueError("Specify the intended same-path return before calculating totals.")
    read = lambda path: json.loads(path.read_text(encoding="utf-8"))
    cars = sorted(evidence.glob("car_*.json"))
    rows = []
    for file in cars:
        car = read(file)
        foot_file = file.with_name(file.name.replace("car_", "foot_", 1))
        foot = read(foot_file)
        raw_file = ROOT / "data/raw/downloaded_trails" / f"{car['trail_id']}.json"
        raw = read(raw_file)
        p = raw["properties"]
        assert str(p["relation_id"]) == car["trail_id"] == foot["trail_id"]
        assert raw["geometry"]["type"] == "MultiLineString"
        lines = [[tuple(point[:2]) for point in line]
                 for line in raw["geometry"]["coordinates"]]
        neighbors = defaultdict(set)
        edges = Counter()
        for line in lines:
            assert len(line) >= 2
            for a, b in zip(line, line[1:]):
                assert a != b
                neighbors[a].add(b)
                neighbors[b].add(a)
                edges[tuple(sorted((a, b)))] += 1
        start = lines[0][0]
        visited, pending = set(), [start]
        while pending:
            v = pending.pop()
            if v not in visited:
                visited.add(v)
                pending.extend(neighbors[v] - visited)
        terminals = sorted(v for v, adjacent in neighbors.items() if len(adjacent) == 1)
        # A single simple path accounts for every saved edge occurrence.
        path_ok = (len(visited) == len(neighbors) and len(terminals) == 2
                   and start in terminals and all(len(n) <= 2 for n in neighbors.values())
                   and all(count == 1 for count in edges.values()))
        end = next((v for v in terminals if v != start), None)
        assert car["response"]["code"] == foot["response"]["code"] == "Ok"
        drive = car["response"]["routes"][0]
        access = foot["response"]["routes"][0]
        road_end = car["response"]["waypoints"][-1]["location"]
        assert road_end == foot["response"]["waypoints"][0]["location"]
        assert distance_km(start, foot["response"]["waypoints"][-1]["location"]) < .001
        values = [p.get(k) for k in ("distance", "ascent", "descent")]
        numeric = all(type(x) in (int, float) and x >= 0 for x in values)
        km = 2 * p["distance"] if path_ok and numeric else None
        ascent = p["ascent"] + p["descent"] if path_ok and numeric else None
        rows.append(dict(
            trail_id=car["trail_id"], ref=p["ref"], grade=p["cai_scale"],
            start_name=p["from"], end_name=p["to"], mapped_start=start, mapped_end=end,
            segment_count=len(lines), vertices=len(neighbors), connected_vertices=len(visited),
            edge_occurrences=edges.total(), distinct_edges=len(edges),
            edge_multiplicity=dict(Counter(edges.values())), terminals=terminals,
            branch_vertices=sum(len(n) > 2 for n in neighbors.values()), path_verified=path_ok,
            mapped_one_way_km=p["distance"], outbound_ascent_m=p["ascent"],
            outbound_descent_m=p["descent"], whole_hike_km=km, whole_hike_ascent_m=ascent,
            road_km=drive["distance"] / 1000, drive_minutes=drive["duration"] / 60,
            road_end=road_end, access_one_way_m=access["distance"],
            access_one_way_seconds=access["duration"], access_return_ascent_m=None,
            walking_with_access_km=None if km is None else km + 2 * access["distance"] / 1000,
            weather="unknown", forecast_date=args.date.isoformat(),
            sources=[str(f.relative_to(ROOT)) for f in
                     (evidence / "README.md", file, foot_file, raw_file)]))
    counts = []

    def stage(label, remaining):
        counts.append(dict(reason=label, rows=len(remaining)))
        print(f"{label}: {len(remaining)} rows.")
        return remaining

    stage("Saved car destinations joined to matching raw and foot records", rows)
    graded = stage("Selected hiking grades", [r for r in rows
                   if r["grade"] in selection.grades.get("hiking", ())])
    verified = stage("Continuous unbranched same-path itinerary verified",
                     [r for r in graded if r["path_verified"]])
    hiking = stage("Whole mapped hike meets distance and ascent caps", [r for r in verified
                   if r["whole_hike_km"] is not None and r["whole_hike_km"] <= args.hike_km
                   and r["whole_hike_ascent_m"] <= args.ascent_m])
    eligible = stage("Within saved road-distance cap", [r for r in hiking
                     if r["road_km"] <= args.road_km])
    ordered = sorted(eligible, key=lambda r: (r["road_km"], r["whole_hike_km"], r["trail_id"]))
    shortlist = ordered[:3]
    # Membership and count checks are independent of display order.
    expected_ids = {r["trail_id"] for r in rows if r["grade"] in selection.grades.get("hiking", ())
                    and r["path_verified"] and r["whole_hike_km"] is not None
                    and r["whole_hike_km"] <= args.hike_km
                    and r["whole_hike_ascent_m"] <= args.ascent_m and r["road_km"] <= args.road_km}
    assert {r["trail_id"] for r in eligible} == expected_ids
    assert len(eligible) == len(expected_ids)
    assert shortlist == sorted(eligible, key=lambda r:
                              (r["road_km"], r["whole_hike_km"], r["trail_id"]))[:3]
    report = dict(generator="src/07_hiking_agent.py with src/lecco_saved_search.py",
                  request={k: str(v) for k, v in vars(args).items()},
                  choices=["Hiking; CAI T and E as separately supplied grades",
                           "Only documented Lecco car/foot evidence and matching raw record",
                           "Every consecutive longitude/latitude pair is an edge; shared vertices join",
                           "Require a connected simple path using every recorded edge occurrence",
                           "Explicit same-path return; distance doubled, ascent plus descent",
                           "Access walk separate; its ascent and parking-to-parking ascent unknown",
                           "Rank by road distance, then whole-hike distance, then trail ID",
                           "No saved forecast: weather unknown; no live data; deterministic, no random draws"],
                  counts=counts, confirmed_matches=len(eligible), eligible_ids=sorted(expected_ids),
                  shortlist_ids=[r["trail_id"] for r in shortlist], candidates=rows,
                  verification="Membership, count and ranking assertions passed")
    output = evidence.parent / "assessment.json"
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    text = [f"For {args.date.isoformat()}: {len(eligible)} confirmed mapped-hike matches "
            f"among {len(rows)} saved Lecco driving candidates before shortlisting.",
            "Generated by src/07_hiking_agent.py with src/lecco_saved_search.py.",
            "Counts: " + "; ".join(f"{c['reason']}: {c['rows']}" for c in counts) + "."]
    for r in shortlist:
        text.extend([
            f"CAI {r['ref']} ({r['grade']}): {r['start_name']} → {r['end_name']} → same-path return.",
            f"Trace: {r['segment_count']} segments, {r['connected_vertices']} of {r['vertices']} "
            f"vertices connected, {r['distinct_edges']} edges each recorded once, "
            f"{r['branch_vertices']} branches; terminal coordinates {r['terminals']}.",
            f"Whole mapped hike: 2 × {r['mapped_one_way_km']} = {r['whole_hike_km']} km; "
            f"ascent {r['outbound_ascent_m']} + {r['outbound_descent_m']} = {r['whole_hike_ascent_m']} m.",
            f"Drive from documented Via Sassi station-area reference: {r['road_km']:.2f} km, "
            f"about {r['drive_minutes']:.0f} minutes; ends at {r['road_end']} "
            "in the Piani d’Erna cable-car forecourt/parking area.",
            f"Access: {r['access_one_way_m']} m, {r['access_one_way_seconds']} seconds each way; "
            f"walking including both approaches {r['walking_with_access_km']:.4f} km. "
            "Access ascent unknown; parking-to-parking ascent remains unconfirmed.",
            f"Weather for {r['forecast_date']}: unknown; no saved forecast at this trailhead.",
            "Sources: " + ", ".join(r["sources"])])
    (evidence.parent / "report.md").write_text("\n\n".join(text) + "\n", encoding="utf-8")
    print(f"Confirmed mapped-hike matches before shortlisting: {len(eligible)}.")
    print(f"Report: {output.relative_to(ROOT)}")
