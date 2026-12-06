"""Check the saved Via Vighenzi loop against the requested whole-hike limits."""

import json
from collections import Counter, defaultdict
from math import fsum
from pathlib import Path

from trail_geometry import distance_km


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/raw/downloaded_trails/11067712.json"
MAX_DISTANCE_KM = 8
MAX_ASCENT_M = 400


def main():
    record = json.loads(SOURCE.read_text(encoding="utf-8"))
    properties = record["properties"]
    coordinates = record["geometry"]["coordinates"]
    lines = [[tuple(point[:2]) for point in line] for line in coordinates]
    edges = Counter()
    neighbors = defaultdict(set)
    degrees = Counter()
    for line in lines:
        for start, end in zip(line, line[1:]):
            edges[tuple(sorted((start, end)))] += 1
            neighbors[start].add(end)
            neighbors[end].add(start)
            degrees.update((start, end))

    visited = set()
    pending = [lines[0][0]]
    while pending:
        point = pending.pop()
        if point not in visited:
            visited.add(point)
            pending.extend(neighbors[point] - visited)

    closed = len(visited) == len(degrees) and all(degree % 2 == 0 for degree in degrees.values())
    geometry_km = fsum(distance_km(*edge) * count for edge, count in edges.items())
    repeated = sum(count > 1 for count in edges.values())
    altitude = Counter(point[2] for line in coordinates for point in line)
    print("# Whole-hike check for 11067712.json")
    print()
    print("Source `data/raw/downloaded_trails/11067712.json`. "
          "Script `src/09_check_trail_11067712.py` uses `src/trail_geometry.py`.")
    print()
    print("- The record names Via Vighenzi parking as both endpoints and describes "
          f"a loop returning there. `roundtrip` is `{properties['roundtrip']}`.")
    print(f"- The trace has {len(lines)} saved segments and {edges.total()} edge traversals "
          f"across {len(edges)} distinct edges. {repeated} approach edges appear twice. "
          f"The first and last saved segments match exactly: {lines[0] == lines[-1]}.")
    print(f"- All {len(degrees)} vertices connect to the starting point: "
          f"{len(visited) == len(degrees)}. Odd traversal degrees: "
          f"{sum(degree % 2 for degree in degrees.values())}. "
          f"A closed traversal uses every saved edge occurrence: {closed}.")
    print(f"- The sum of horizontal great-circle distances, including both approach traversals, "
          f"is {geometry_km:.3f} km. The closed mapped distance meets the {MAX_DISTANCE_KM} km limit: "
          f"{closed and geometry_km <= MAX_DISTANCE_KM}.")
    values = {key: properties.get(key) for key in ('distance', 'ascent', 'descent')}
    print(f"- Saved properties: `{json.dumps(values)}`. "
          f"Coordinate elevation counts: `{dict(altitude)}`. "
          f"The {MAX_ASCENT_M} m ascent limit remains unverified.")


if __name__ == "__main__":
    main()
