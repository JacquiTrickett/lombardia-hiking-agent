"""Print a read-only inventory of fields needed for whole-hike totals."""

import json
import math
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "downloaded_trails"
MEASUREMENTS = ("distance", "ascent", "descent")


def has_measurement(properties, field):
    value = properties.get(field)
    return type(value) in (int, float) and math.isfinite(value) and value >= 0


def main():
    records = {}
    for path in sorted(RAW.glob("*.json")):
        with path.open(encoding="utf-8") as file:
            records[path.stem] = json.load(file)

    counts = Counter()
    usable = Counter()
    for record in records.values():
        properties = record["properties"]
        flag = json.dumps(properties["roundtrip"]) if "roundtrip" in properties else "absent"
        counts[flag] += 1
        available = {field for field in MEASUREMENTS if has_measurement(properties, field)}
        for field in available:
            usable[flag, field] += 1
        if {"distance", "ascent"} <= available:
            usable[flag, "distance and ascent"] += 1
        if set(MEASUREMENTS) <= available:
            usable[flag, "all three"] += 1

    print("# Session 3 guided run · Whole-hike input check")
    print()
    print("Source: `data/raw/downloaded_trails/`. Script: `src/02_inspect_whole_hike_inputs.py`.")
    print()
    print("This inventory covers the whole catalogue. A usable measurement is a finite, "
          "non-negative JSON number. Null, absent, or text values do not count as usable.")
    print()
    print("| Recorded `roundtrip` | Records | Usable distance | Usable ascent | Usable descent | Usable distance and ascent | All three usable |")
    print("| --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for flag, count in sorted(counts.items()):
        columns = (*MEASUREMENTS, "distance and ascent", "all three")
        values = " | ".join(f"{usable[flag, field]:,}" for field in columns)
        print(f"| `{flag}` | {count:,} | {values} |")
    print()
    print("The route flag says whether a mapped route is circular. A `no` flag "
          "supports considering a same-trail return as an itinerary choice. It does "
          "not confirm current access or establish a different return route.")
    print()
    print("## Examples from the original records")
    print()
    loop_id = "11092843"
    loop_record = records[loop_id]
    loop = loop_record["properties"]
    lines = loop_record["geometry"]["coordinates"]
    endpoints_match = lines[0][0][:2] == lines[-1][-1][:2]
    endpoint_sentence = "The stored first and last positions match." if endpoints_match else (
        "The stored first and last positions differ."
    )
    print(f"- **Mapped loop, `{loop_id}.json`.** The circular flag is "
          f"`{loop['roundtrip']}`. {endpoint_sentence} Use the mapped values once, "
          f"giving **{loop['distance']:g} km** and **{loop['ascent']:g} m** of ascent.")

    out_id = "15084123"
    outbound = records[out_id]["properties"]
    distance = outbound["distance"]
    ascent = outbound["ascent"]
    descent = outbound["descent"]
    print(f"- **Same-trail out-and-back calculation, `{out_id}.json`.** The circular "
          f"flag is `{outbound['roundtrip']}`. Retracing the route gives "
          f"{distance:g} × 2 = **{2 * distance:g} km** and {ascent:g} + {descent:g} = "
          f"**{ascent + descent:g} m** of ascent.")

    unknown_id = "10047631"
    unknown = records[unknown_id]["properties"]
    print(f"- **Unknown route type, `{unknown_id}.json`.** The circular flag is "
          f"`{json.dumps(unknown['roundtrip'])}`. The record gives {unknown['distance']:g} km, "
          f"{unknown['ascent']:g} m of ascent, and {unknown['descent']:g} m of descent. "
          "The route type must be established before choosing a whole-hike calculation.")
    print()
    print("These examples illustrate the distance and ascent calculations. "
          "Proximity to Bergamo, weather, and shortlist eligibility are evaluated in later steps.")


if __name__ == "__main__":
    main()
