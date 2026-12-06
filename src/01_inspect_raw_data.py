"""Print the first data report using only the raw trail index and records."""

import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
FIELDS = ("distance", "ascent", "cai_scale", "duration_forward", "duration_backward")
FORECAST_PREFIXES = ("weather", "forecast", "precip", "wind", "temperature")


def load_json(path):
    with path.open(encoding="utf-8") as file:
        return json.load(file)


def main():
    index = load_json(RAW / "trails_ids.json")
    paths = sorted((RAW / "downloaded_trails").glob("*.json"))
    records = {path.stem: load_json(path) for path in paths}
    properties = {trail_id: record["properties"] for trail_id, record in records.items()}
    feature_types = Counter(record["type"] for record in records.values())
    geometry_types = Counter(record["geometry"]["type"] for record in records.values())
    grades = Counter(attrs.get("cai_scale") for attrs in properties.values())
    counts = {
        field: Counter(
            "absent" if field not in attrs else type(attrs[field]).__name__
            for attrs in properties.values()
        )
        for field in FIELDS
    }
    forecast_fields = sorted({
        field for attrs in properties.values() for field in attrs
        if field.lower().startswith(FORECAST_PREFIXES)
    })

    print("# Session 1 · First read-only data report")
    print()
    print("Source files are in `data/raw/`. Script: `src/01_inspect_raw_data.py`.")
    print()
    print("## Coverage and structure")
    print()
    print(f"- The index lists **{len(index):,} trail IDs** and the folder contains "
          f"**{len(paths):,} trail JSON files**.")
    print(f"- Indexed IDs without a file: {len(index.keys() - records.keys()):,}. "
          f"Files without an indexed ID: {len(records.keys() - index.keys()):,}.")
    print(f"- Record types: {dict(feature_types)}. Geometry types: {dict(geometry_types)}.")
    print()
    print("## Fields relevant to recommendations")
    print()
    print("| Field | Numbers | Text | JSON null | Key absent |")
    print("| --- | ---: | ---: | ---: | ---: |")
    for field in FIELDS:
        types = counts[field]
        print(f"| `{field}` | {types['int'] + types['float']:,} | {types['str']:,} | "
              f"{types['NoneType']:,} | {types['absent']:,} |")
    print()
    print("Difficulty codes recorded in `cai_scale`: "
          + ", ".join(f"`{code}` ({count:,})" for code, count in grades.most_common())
          + ".")
    print(f"Forecast-like property names found by the name scan: {len(forecast_fields)}.")
    print("Confirm units, difficulty definitions, and the distance convention during "
          "the data dictionary step. Use separate forecast evidence for weather comparisons.")
    print()
    print("## Source examples for hand verification")
    print()
    for trail_id, fields in (
        ("10753358", ("distance", "ascent", "cai_scale")),
        ("11067712", ("distance", "ascent")),
    ):
        attrs = properties[trail_id]
        values = ", ".join(f"`{field}` = `{json.dumps(attrs[field])}`" for field in fields)
        print(f"- `data/raw/downloaded_trails/{trail_id}.json`: {values}.")


if __name__ == "__main__":
    main()
