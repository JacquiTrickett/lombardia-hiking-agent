"""Compare proximity-first and constraint-first shortlists on saved Bergamo routes."""

from collections import Counter, defaultdict
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/session_4/saved_bergamo_comparison"
ROUTING = Path("results/session_3/guided/04c_routing_evidence.json")
SCENARIOS = {"A": (Decimal("25"), Decimal("8")),
             "B": (Decimal("15"), Decimal("8")),
             "C": (Decimal("26"), Decimal("3.7"))}
EXPECTED = {"A": {"12496778"}, "B": set(), "C": {"12252749"}}
LIMIT = 3


def read(path):
    return json.loads((ROOT / path).read_text(), parse_float=Decimal)


def closed_trace(record):
    """Verify the complete undirected multigraph, retaining every recorded edge."""
    assert record["geometry"]["type"] == "MultiLineString"
    neighbours = defaultdict(set)
    degree = Counter()
    edges = Counter()
    for segment in record["geometry"]["coordinates"]:
        assert len(segment) >= 2
        for start, end in zip(segment, segment[1:]):
            a, b = tuple(start[:2]), tuple(end[:2])
            if a == b:
                continue  # Zero-length pairs contribute no mapped edge.
            edges[tuple(sorted((a, b)))] += 1
            neighbours[a].add(b)
            neighbours[b].add(a)
            degree[a] += 1
            degree[b] += 1
    assert edges
    seen = set()
    pending = [next(iter(neighbours))]
    while pending:
        point = pending.pop()
        if point not in seen:
            seen.add(point)
            pending.extend(neighbours[point] - seen)
    # These two examples are single connected cycles: no unverified connector,
    # ambiguous branch, or unrecorded return is required.
    assert seen == set(neighbours)
    assert set(degree.values()) == {2}
    assert record["properties"]["roundtrip"] == "yes"
    return {"connected": True, "all_vertex_degrees_two": True,
            "vertices": len(seen), "recorded_edges": sum(edges.values()),
            "edge_multiplicity_histogram": dict(Counter(edges.values()))}


def violations(candidate, road, hike):
    checks = [(candidate["road_km"] > road, f"road {candidate['road_km']} km > {road} km"),
              (candidate["hike_km"] > hike, f"whole hike {candidate['hike_km']} km > {hike} km"),
              (candidate["ascent_m"] > 400, "ascent > 400 m"),
              (candidate["grade"] not in ("T", "E"), "grade outside CAI T/E")]
    return [reason for failed, reason in checks if failed]


def select(rows, predicate, reason, log):
    selected = [row for row in rows if predicate(row)]
    message = f"{reason}: {len(selected)} remain of {len(rows)}; {len(rows)-len(selected)} removed."
    print(message)
    log.append(message)
    return selected


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    log = []
    evidence = read(ROUTING)
    assert evidence["origin"]["name"] == "Bergamo railway station"
    matrix = evidence["matrix"]["response"]
    assert matrix["code"] == "Ok"
    sources = [ROUTING]
    candidates = []
    for destination, metres, seconds in zip(evidence["destinations"], matrix["distances"][0],
                                           matrix["durations"][0], strict=True):
        ident = destination["trail_id"]
        path = Path(f"data/raw/downloaded_trails/{ident}.json")
        record = read(path)
        p = record["properties"]
        candidates.append({"id": ident, "name": destination["name"],
                           "road_km": metres / 1000, "drive_minutes": seconds / 60,
                           "hike_km": p["distance"], "ascent_m": p["ascent"],
                           "grade": p["cai_scale"], "geometry": closed_trace(record)})
        sources.append(path)
    assert {row["id"] for row in candidates} == {"12496778", "12252749"}
    print(f"Destination-ID join to matching raw records: {len(candidates)} rows; no unmatched rows.")
    log.append(f"Destination-ID join: {len(candidates)} rows; no unmatched rows.")
    # Stable input order breaks a road-distance tie; there are no ties here.
    ranked = sorted(candidates, key=lambda row: row["road_km"])
    results = []
    for label, (road, hike) in SCENARIOS.items():
        eligible = select(candidates, lambda r: r["grade"] in ("T", "E"), f"{label}: CAI T/E", log)
        eligible = select(eligible, lambda r: r["hike_km"] <= hike, f"{label}: whole hike <= {hike} km", log)
        eligible = select(eligible, lambda r: r["ascent_m"] <= 400, f"{label}: ascent <= 400 m", log)
        eligible = select(eligible, lambda r: r["road_km"] <= road, f"{label}: road <= {road} km", log)
        # Membership verification is independent of the displayed sort order.
        assert {row["id"] for row in eligible} == EXPECTED[label]
        assert len(eligible) == len(EXPECTED[label])
        for method in ("Baseline", "Hiking agent"):
            pool = ranked if method == "Baseline" else sorted(eligible, key=lambda r: r["road_km"])
            shown = pool[:LIMIT]
            print(f"{label} {method}: shortlist cap {LIMIT}: {len(shown)} remain of {len(pool)}.")
            log.append(f"{label} {method}: shortlist cap {LIMIT}: {len(shown)} of {len(pool)}.")
            assert [r["road_km"] for r in shown] == sorted(r["road_km"] for r in shown)
            checked = [{"id": r["id"], "name": r["name"], "violations": violations(r, road, hike)} for r in shown]
            bad = sum(bool(r["violations"]) for r in checked)
            valid = len(shown) - bad
            results.append({"scenario": label, "method": method, "confirmed_matches": len(eligible),
                            "returned": checked, "returned_count": len(shown), "violating_count": bad,
                            "violation_rate_percent": None if not shown else 100 * bad / len(shown),
                            "valid_returned_count": valid,
                            "found_valid_when_exists": None if not eligible else valid > 0})
        command = [sys.executable, str(ROOT / "src/07_hiking_agent.py"), "--activity", "hiking",
                   "--difficulty", "T", "--difficulty", "E", "--origin", "Bergamo railway station",
                   "--date", "2026-12-06", "--road-km", str(road), "--hike-km", str(hike), "--ascent-m", "400"]
        run = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=True)
        (OUT / f"agent_{label}.txt").write_text(run.stdout)
        assert f"Confirmed matches before shortlisting: {len(eligible)}." in run.stdout
        displayed = [line.split(" · CAI")[0][2:] for line in run.stdout.splitlines() if line.startswith("- ")]
        expected_order = [r["name"] for r in sorted(eligible, key=lambda r: r["road_km"])[:LIMIT]]
        assert displayed == expected_order
    audit = {"origin": evidence["origin"]["name"], "date": "2026-12-06", "shortlist_limit": LIMIT,
             "allowed_grades": ["T", "E"], "max_ascent_m": 400,
             "scenarios": {k: {"road_km": v[0], "hike_km": v[1]} for k, v in SCENARIOS.items()},
             "sources_sha256": {str(p): hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources},
             "candidates": candidates, "results": results, "filter_log": log}
    (OUT / "comparison.json").write_text(json.dumps(audit, indent=2, default=str) + "\n")
    lines = ["# Saved Bergamo method comparison", "",
             "Generated by `src/11_compare_saved_bergamo.py`.", "",
             "Origin: Bergamo railway station. Date: 6 December 2026. Ordinary hiking, CAI T or E; "
             "maximum whole-hike ascent 400 m; shortlist cap three for both methods.", "",
             "| Candidate | Road km | Estimated drive min | Whole hike km | Ascent m | CAI |",
             "| --- | ---: | ---: | ---: | ---: | --- |"]
    for r in ranked:
        lines.append(f"| {r['name']} (`{r['id']}`) | {r['road_km']} | {r['drive_minutes']:.2f} | {r['hike_km']} | {r['ascent_m']} | {r['grade']} |")
    lines += ["", "| Scenario (road / hike caps) | Method | Returned hikes, in order | Confirmed matches before cap | Returned | Violates any limit | Violation rate | Found valid when one existed? |",
              "| --- | --- | --- | ---: | ---: | ---: | --- | --- |"]
    for r in results:
        road, hike = SCENARIOS[r['scenario']]
        names = "; ".join(x["name"] for x in r["returned"]) or "None"
        rate = "Not calculable (empty shortlist)" if not r["returned_count"] else f"{r['violating_count']}/{r['returned_count']} ({r['violation_rate_percent']:g}%)"
        found = "N/A — no valid candidate existed" if r["found_valid_when_exists"] is None else f"{'Yes' if r['found_valid_when_exists'] else 'No'} ({r['valid_returned_count']} valid returned / {r['confirmed_matches']} existed)"
        lines.append(f"| {r['scenario']} ({road} km / {hike} km) | {r['method']} | {names} | {r['confirmed_matches']} | {r['returned_count']} | {r['violating_count']} | {rate} | {found} |")
    lines += ["", "## Per-return violations", ""]
    for r in results:
        for item in r["returned"]:
            lines.append(f"- {r['scenario']}, {r['method']}, {item['name']}: {', '.join(item['violations']) or 'none; all limits met'}.")
    lines += ["", "## Interpretation and analysis choices", "",
              "The baseline returns both destinations in every scenario. Its violation rates are 1/2 (50%) in A, "
              "2/2 (100%) in B, and 1/2 (50%) in C. The agent returns one valid hike in A, none in B, and one "
              "valid hike in C. Its nonempty shortlists each have 0/1 (0%) violations; B has no denominator. "
              "Both methods find a valid hike in both scenarios where one exists (2/2, 100%). "
              "The agent correctly reports no match in B; the baseline returns two invalid hikes. "
              "Thus these saved examples show better constraint compliance, but no improvement in finding at least "
              "one valid hike when one exists. C also shows that the farther destination can be the sole valid choice. "
              "This is a deterministic comparison on two saved candidates, not an estimate of performance across the catalogue or a causal claim.", "",
              "- Use only the saved routing destinations and their matching raw records as comparison data; no catalogue expansion or new routing.",
              "- Apply inclusive limits to Decimal values read directly from JSON, before display rounding. Rank by road distance alone; stable source order resolves ties (none occur).",
              "- Verify both complete geometry multigraphs using every consecutive longitude/latitude pair and shared interior vertices, retaining edge multiplicity. Both are connected cycles with all vertex degrees two; no return or connector is missing. Use each raw loop's distance and ascent once. Geometry rules and earlier results are unchanged.",
              "- Baseline ranking and truncation precede all constraint checks; no refill or removal follows the audit. Agent filtering precedes counting, ranking, and truncation. Count a returned hike once even if it breaks multiple limits.",
              "- Verify eligible IDs as sets against independently specified expected membership, then verify shortlist road order separately. Run `src/07_hiking_agent.py` with explicit hiking and separate T/E arguments for each scenario; assert its counts and displayed order match. Saved stdout is in `agent_A.txt`, `agent_B.txt`, and `agent_C.txt`.",
              "- Date is retained as request context. No weather or winter-suitability criterion is part of this comparison. The existing entry point reads its saved forecast for annotation only; that forecast does not enter comparison metrics. These are catalogue-limit matches, not confirmation of conditions on the requested date.",
              "- Empty-shortlist violation rates are undefined. When no eligible hike exists, valid-discovery success is N/A, rather than a success or failure. Baseline confirmed-match counts are post-return audit context and do not influence selection.",
              "- No randomness or model API calls are used by the generating script, so no random seed is needed. Filter/join/shortlist counts are printed and saved in `comparison.json`.", "",
              "## Sources", ""]
    for p in sources:
        lines.append(f"- [{p.name}](../../../{p})")
    lines += ["", "Input hashes, exact comparison values, geometry verification, and per-return audits are saved in `comparison.json`. Earlier runs and raw inputs are read only."]
    (OUT / "comparison.md").write_text("\n".join(lines) + "\n")
    print(f"Saved comparison to {OUT}")


if __name__ == "__main__":
    main()
