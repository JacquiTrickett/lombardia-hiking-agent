"""Audit the sixteen geometry differences using every saved trace vertex."""
from collections import Counter, defaultdict, deque
import json
import runpy
import sys

from analyze_bergamo import ROOT, STATION, metres_between, read

RESULTS = ROOT / "results"


def trace_graph(edges):
    graph = defaultdict(set)
    for start, end in edges:
        graph[start].add(end)
        graph[end].add(start)
    return graph


def count_components(graph):
    unseen = set(graph)
    count = 0
    while unseen:
        pending = [unseen.pop()]
        while pending:
            connected = graph[pending.pop()] & unseen
            unseen.difference_update(connected)
            pending.extend(connected)
        count += 1
    return count


def path_sections(graph, edge_counts):
    """Describe each path between termini or junctions, including attached rings."""
    sections = []
    visited = set()
    for start in sorted(point for point in graph if len(graph[point]) != 2):
        for neighbour in sorted(graph[start]):
            path = [start, neighbour]
            first_edge = tuple(sorted(path))
            if first_edge in visited:
                continue
            while len(graph[path[-1]]) == 2:
                path.append(next(iter(graph[path[-1]] - {path[-2]})))
            edges = [tuple(sorted(pair)) for pair in zip(path, path[1:])]
            visited.update(edges)
            sections.append({
                "terminal_or_junction_degrees": [len(graph[path[0]]), len(graph[path[-1]])],
                "closed_section": path[0] == path[-1],
                "length_m": round(sum(metres_between(*edge) for edge in edges), 2),
                "edge_multiplicities": dict(sorted(Counter(edge_counts[edge] for edge in edges).items())),
            })
    assert visited == edge_counts.keys(), "Expected paths or rings joined to a junction in this review"
    return sections


def inspect(feature):
    lines = [[tuple(vertex[:2]) for vertex in line] for line in feature["geometry"]["coordinates"]]
    endpoint_graph = trace_graph((line[0], line[-1]) for line in lines)
    edges = Counter(tuple(sorted(pair)) for line in lines for pair in zip(line, line[1:]) if pair[0] != pair[1])
    graph = trace_graph(edges)
    components = count_components(graph)
    degree_counts = Counter(map(len, graph.values()))
    termini = [vertex for vertex, neighbours in graph.items() if len(neighbours) == 1]
    traversal_degrees = Counter()
    for (a, b), multiplicity in edges.items():
        traversal_degrees[a] += multiplicity
        traversal_degrees[b] += multiplicity
    return {
        "segment_endpoint_components": count_components(endpoint_graph),
        "full_trace_components": components,
        "full_trace_distinct_degree_counts": dict(sorted(degree_counts.items())),
        "cycles_in_distinct_trace": len(edges) - len(graph) + components,
        "open_chain_endpoint_gap_m": round(metres_between(*termini), 2)
        if degree_counts[1] == 2 and set(degree_counts) <= {1, 2} else None,
        "distinct_trace_length_m": round(sum(metres_between(*edge) for edge in edges), 2),
        "trace_length_with_recorded_repeats_m": round(sum(metres_between(*edge) * n
                                                          for edge, n in edges.items()), 2),
        "repeated_edges": sum(n - 1 for n in edges.values()),
        "closed_walk_covers_each_edge_as_recorded": components == 1
        and all(degree % 2 == 0 for degree in traversal_degrees.values()),
        "sections": path_sections(graph, edges),
    }



def matched_connector(target, candidate):
    target_lines = target["geometry"]["coordinates"]
    degrees = Counter(tuple(vertex[:2]) for line in target_lines
                      for edge in zip(line, line[1:]) if edge[0][:2] != edge[1][:2] for vertex in edge)
    start, end = [point for point, degree in degrees.items() if degree == 1]
    lines = candidate["geometry"]["coordinates"]
    points = {tuple(vertex[:2]) for line in lines for vertex in line}
    if start not in points or end not in points:
        return None
    graph = trace_graph((tuple(first[:2]), tuple(second[:2]))
                        for line in lines for first, second in zip(line, line[1:]))
    if start not in graph or end not in graph:
        return None
    pending = deque([start])
    previous = {start: None}
    while pending and end not in previous:
        point = pending.popleft()
        for neighbour in sorted(graph[point] - previous.keys()):
            previous[neighbour] = point
            pending.append(neighbour)
    if end not in previous:
        return None
    path = [end]
    while path[-1] != start:
        path.append(previous[path[-1]])
    path_points = set(path)
    ordinates = {vertex[2] for line in lines for vertex in line
                 if len(vertex) > 2 and tuple(vertex[:2]) in path_points}
    return {"horizontal_length_m": round(sum(metres_between(a, b) for a, b in zip(path, path[1:])), 2),
            "edge_count": len(path) - 1, "saved_third_ordinates": sorted(ordinates)}


def find_connectors(results):
    raw = ROOT / "data/raw/downloaded_trails"
    targets = {row["id"]: read(raw / f"{row['id']}.json")
               for row in results if row["open_chain_endpoint_gap_m"] is not None}
    for path in sorted(raw.glob("*.json")):
        candidate = read(path)
        for trail_id, target in targets.items():
            if path.stem == trail_id:
                continue
            match = matched_connector(target, candidate)
            if match:
                props = candidate["properties"]
                yield {"trail_id": trail_id, "connector_id": path.stem, "ref": props.get("ref"),
                       "public_page": props.get("public_page"), **match}

def main():
    audit = read(RESULTS / "comparison_before_geometry_fix.json")
    route_ids = {row["trail_id"] for row in read(ROOT / "evidence/04c_routing_evidence.json")["destinations"]}
    guided_src = ROOT.parent / "src"
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(guided_src))
    guided_geo = runpy.run_path(str(guided_src / "04b_verify_trailheads.py"))
    assert STATION == list(guided_geo["BERGAMO_STATION"])
    results = []
    for mismatch in audit["guided_only_hiking_passes"]:
        trail_id = mismatch["id"]
        feature = read(ROOT / "data/raw/downloaded_trails" / f"{trail_id}.json")
        props = feature["properties"]
        stats = inspect(feature)
        assert stats["full_trace_components"] == 1
        lines = guided_geo["_mapped_lines"](feature)
        near = bool(guided_geo["_could_be_near_station"](lines))
        row = {
            "id": trail_id, "original_autonomous_reason": mismatch["autonomous_reason"],
            "saved_grade": props.get("cai_scale"), "saved_flag": props.get("roundtrip"),
            "saved_ref": props.get("ref"), "saved_name": props.get("name"),
            "saved_from": props.get("from"), "saved_to": props.get("to"),
            "saved_distance_km": props.get("distance"), "saved_ascent_m": props.get("ascent"),
            "saved_descent_m": props.get("descent"), "saved_description": props.get("description"),
            "public_page": props.get("public_page"),
            "passes_guided_geographic_screen": near, "saved_car_route": trail_id in route_ids,
            **stats,
        }
        results.append(row)
        print(f"{trail_id}: {stats['segment_endpoint_components']} endpoint component(s), "
              f"{stats['full_trace_components']} full-trace component(s), "
              f"distinct vertex degrees {stats['full_trace_distinct_degree_counts']}, "
              f"{stats['repeated_edges']} recorded repeated edge(s)")

    supported = [row["id"] for row in results
                 if row["saved_flag"] == "yes" and row["closed_walk_covers_each_edge_as_recorded"]]
    assert supported == ["4558985"] and len(results) == 16
    assert not any(row["passes_guided_geographic_screen"] or row["saved_car_route"] for row in results)
    connectors = list(find_connectors(results))
    assert {(row["trail_id"], row["connector_id"]) for row in connectors} == {
        ("12275702", "9807829"), ("14047739", "2128626")}
    print(f"Found {len(connectors)} other catalogue traces joining both open termini exactly.")
    print(f"Reviewed {len(results)} rows. Full trace supports {len(supported)} additional closed outing. "
          "The geographic screen would remove all reviewed rows by its distance lower bound; none has saved car routing.")
    output = {"reviewed_count": len(results), "confirmed_closed_trace_ids": supported,
              "hike_count_if_confirmed_trace_accepted": audit["autonomous_hiking_passes"] + len(supported),
              "guided_geographic_passes_in_review": 0, "saved_routed_records_in_review": 0,
              "connectors_matching_both_termini": connectors, "trails": results}
    (RESULTS / "geometry_review_audit.json").write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
