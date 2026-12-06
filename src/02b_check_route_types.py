"""Compare saved route flags, geometry, and the secondary terrain-model flag."""

import json
import math
from collections import Counter, defaultdict
from pathlib import Path

from trail_geometry import distance_km


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "downloaded_trails"
SHAPES = ("closed circuit", "open path", "ambiguous")


def inspect_geometry(geometry):
    """Classify exact joins between horizontal positions in a MultiLineString."""
    neighbors = defaultdict(set)
    duplicate_edge = False
    length = 0.0
    if geometry.get("type") != "MultiLineString":
        return "ambiguous", None

    for line in geometry["coordinates"]:
        positions = [tuple(point[:2]) for point in line]
        for start, end in zip(positions, positions[1:]):
            if start == end:
                continue
            duplicate_edge |= end in neighbors[start]
            neighbors[start].add(end)
            neighbors[end].add(start)
            length += distance_km(start, end)

    if not neighbors or duplicate_edge:
        return "ambiguous", length

    visited = set()
    remaining = [next(iter(neighbors))]
    while remaining:
        point = remaining.pop()
        if point not in visited:
            visited.add(point)
            remaining.extend(neighbors[point] - visited)

    degrees = Counter(len(adjacent) for adjacent in neighbors.values())
    if len(visited) != len(neighbors) or degrees.keys() - {1, 2}:
        return "ambiguous", length
    if degrees[1] == 0:
        return "closed circuit", length
    if degrees[1] == 2:
        return "open path", length
    return "ambiguous", length


def main():
    shapes = Counter()
    secondary = Counter()
    both = {"yes": [], "no": []}
    conflicting = []
    for path in sorted(RAW.glob("*.json")):
        with path.open(encoding="utf-8") as file:
            record = json.load(file)
        properties = record["properties"]
        primary = properties.get("roundtrip")
        primary = primary if primary in ("yes", "no") else "unknown"
        flag = (properties.get("dem_data") or {}).get("round_trip")
        flag = {True: "yes", False: "no"}[flag] if type(flag) is bool else "absent"
        shape, length = inspect_geometry(record["geometry"])
        geometry_flag = {"closed circuit": "yes", "open path": "no"}.get(shape)

        shapes[primary, shape] += 1
        secondary[primary, flag] += 1
        if primary == "unknown" and geometry_flag == flag:
            both[flag].append((path.stem, properties.get("distance"), length))
        if primary == "unknown" and geometry_flag and flag != "absent" and geometry_flag != flag:
            conflicting.append(path.stem)

    overlap = sum(secondary[primary, flag] for primary in ("yes", "no") for flag in ("yes", "no"))
    agree = sum(secondary[flag, flag] for flag in ("yes", "no"))
    corroborated = sum(map(len, both.values()))
    unknown = sum(shapes["unknown", shape] for shape in SHAPES)

    print("# Session 3 guided run · Route type cross-check")
    print()
    print("Source: `data/raw/downloaded_trails/`. Script: `src/02b_check_route_types.py`.")
    print()
    print("The geometry check joins mapped segments at exact longitude and latitude positions. "
          "A closed circuit is a single connected graph where every point joins two edges. "
          "An open path has two endpoints and no branches. Disconnected paths, branches, "
          "and repeated edges are marked ambiguous. Small coordinate gaps can make otherwise "
          "valid routes ambiguous.")
    print()
    print("| Primary route flag | Closed circuit | Open path | Ambiguous | Secondary yes | Secondary no | Secondary absent |")
    print("| --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for primary in ("yes", "no", "unknown"):
        counts = [shapes[primary, shape] for shape in SHAPES]
        counts.extend(secondary[primary, flag] for flag in ("yes", "no", "absent"))
        print(f"| {primary} | " + " | ".join(f"{count:,}" for count in counts) + " |")
    print()
    print(f"The secondary flag matched the primary flag in {agree:,} of {overlap:,} "
          "records where both were present. The primary flag is a catalogue reference. "
          "The secondary flag and shape may draw on the same mapping data.")
    print()
    print(f"Among {unknown:,} unknown primary flags, **{corroborated:,} have agreement "
          "between a clear mapped shape and the secondary flag**. "
          f"These comprise {len(both['yes']):,} mapped loops and {len(both['no']):,} mapped open routes.")
    print(f"The remaining {unknown - corroborated:,} are unresolved under this check, "
          f"including {len(conflicting):,} with a direct conflict between a clear shape "
          "and the secondary flag.")
    print()
    print("## Corroborated mapped route types")
    print()
    print("Geometry lengths sum the stored segments using horizontal great-circle distances. "
          "The comparison checks the length of the mapped line. It does not measure access "
          "walks, a separate return, or actual field conditions.")
    print()
    print("| Trail file ID | Mapped route type | Recorded distance (km) | Measured geometry (km) | Absolute difference (km) |")
    print("| --- | --- | ---: | ---: | ---: |")
    comparable = 0
    close = 0
    for flag, rows in both.items():
        label = "Loop" if flag == "yes" else "Open route"
        for trail_id, recorded, geometry_km in rows:
            distance = difference = "Unavailable"
            if type(recorded) in (int, float) and math.isfinite(recorded):
                comparable += 1
                gap = abs(recorded - geometry_km)
                close += gap <= 0.1
                distance, difference = f"{recorded:g}", f"{gap:.2f}"
            print(f"| `{trail_id}` | {label} | {distance} | {geometry_km:.2f} | {difference} |")
    print()
    print(f"{close:,} of {comparable:,} comparable distances are within 0.1 km before "
          "rounding. This is a descriptive comparison, not a rule for accepting a hiking "
          "distance.")
    print()
    print("This check uses the saved files only. No public trail page or field evidence "
          "was used to verify a route independently. An open route still needs an explicit "
          "return plan before its whole-hike totals can be evaluated.")


if __name__ == "__main__":
    main()
