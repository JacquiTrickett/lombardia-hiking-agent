"""Verify whole-hike calculations on the three Session 3 source examples."""

import json
from collections import Counter
from pathlib import Path

from whole_hike import HikeTotals, WholeHikeAssessment, assess_whole_hike


ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "downloaded_trails"
MAX_DISTANCE_KM = 8
MAX_ASCENT_M = 400
UNKNOWN_LOOP = HikeTotals("mapped loop", 2.9, 47)
UNKNOWN_RETURN = HikeTotals("same-trail out-and-back", 5.8, 282)
EXPECTED = {
    "11092843": WholeHikeAssessment("within_limits", (HikeTotals("mapped loop", 3.7, 337),)),
    "15084123": WholeHikeAssessment("over_limit", (HikeTotals("same-trail out-and-back", 10, 784),)),
    "10047631": WholeHikeAssessment(
        "unconfirmed", (UNKNOWN_LOOP, UNKNOWN_RETURN), (UNKNOWN_LOOP, UNKNOWN_RETURN)
    ),
}


def main():
    actual = {}
    for trail_id, expected in EXPECTED.items():
        with (RAW / f"{trail_id}.json").open(encoding="utf-8") as file:
            properties = json.load(file)["properties"]
        result = assess_whole_hike(
            properties, max_distance_km=MAX_DISTANCE_KM, max_ascent_m=MAX_ASCENT_M
        )
        if result != expected:
            raise SystemExit(f"{trail_id}: expected {expected!r}, got {result!r}")
        actual[trail_id] = result

    counts = Counter(result.status for result in actual.values())
    secondary_count = sum(bool(result.secondary_options) for result in actual.values())
    if counts["within_limits"] != 1 or secondary_count != 1:
        raise SystemExit(f"Unexpected example counts: {counts}, secondary trails: {secondary_count}")

    print("# Session 3 guided run · Whole-hike calculation check")
    print()
    print("Source: `data/raw/downloaded_trails/`. Script: `src/03_verify_whole_hike.py`.")
    print("Calculation: `src/whole_hike.py`. Expected results come from the hand-worked examples in "
          "`results/session_3/guided/02_input_check.md` and the approved total limits.")
    print()
    print(f"The example limits are {MAX_DISTANCE_KM:g} km and {MAX_ASCENT_M:g} m of whole-hike ascent. "
          "This step checks those two limits only.")
    print()
    print("| Trail file ID | Scenario | Distance (km) | Ascent (m) | Result |")
    print("| --- | --- | ---: | ---: | --- |")
    labels = {
        "within_limits": "Within both limits",
        "over_limit": "Over limit",
        "unconfirmed": "Unconfirmed, secondary only",
    }
    for trail_id, result in actual.items():
        conditional = " (if confirmed)" if result.status == "unconfirmed" else ""
        for scenario in result.scenarios:
            print(f"| `{trail_id}` | {scenario.route_type}{conditional} | {scenario.distance_km:g} | "
                  f"{scenario.ascent_m:g} | {labels[result.status]} |")
    print()
    print(f"Verified examples: {len(actual)}. Within both limits: {counts['within_limits']}. "
          f"Over limit: {counts['over_limit']}. Secondary trails: {secondary_count}.")
    print("The secondary trail contributes zero to the within-limits count. "
          "This example count does not establish eligibility for the Bergamo shortlist.")


if __name__ == "__main__":
    main()
