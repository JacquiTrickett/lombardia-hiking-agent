"""Verify the supplied point forecast and record a daylight walking budget.

Weather advice is a judgment, separate from the unchanged geometric eligibility.
No live requests, random draws, or model calls are made by this script.
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/session_4/lecco-origin/weather-follow-up"
FORECAST = OUT / "forecast_902_2026-12-06.json"


def main():
    read = lambda p: json.loads(p.read_text(encoding="utf-8"))
    f = read(FORECAST)
    prior = read(OUT.parent / "assessment.json")
    raw = read(ROOT / "data/raw/downloaded_trails/14597941.json")
    r = f["response"]
    target = "2026-12-06"
    start = raw["geometry"]["coordinates"][0][0][:2]
    assert f["trail_id"] == str(raw["properties"]["relation_id"])
    assert [f["requested_start"]["longitude"], f["requested_start"]["latitude"]] == start
    assert f["forecast_date"] == target
    assert r["timezone"] == "Europe/Rome"
    zone = ZoneInfo(r["timezone"])
    stamp = lambda value: datetime.fromisoformat(value).replace(tzinfo=zone)
    assert stamp(target + "T12:00").utcoffset().total_seconds() == r["utc_offset_seconds"] == 3600
    h = r["hourly"]
    assert h["time"] == [f"{target}T{hour:02d}:00" for hour in range(24)]
    assert all(len(values) == len(h["time"]) for values in h.values())
    assert r["daily"]["time"] == [target]
    sunrise, sunset = (stamp(r["daily"][key][0]) for key in ("sunrise", "sunset"))
    assert sunrise.date().isoformat() == sunset.date().isoformat() == target
    indices = [i for i, t in enumerate(h["time"]) if 10 <= stamp(t).hour <= 14]
    print(f"Weather filter: {len(indices)} of {len(h['time'])} hourly rows retained; "
          "10:00–14:00 local covers the proposed start window and walking allowance.")
    selected = [{key: value[i] for key, value in h.items()} for i in indices]
    p = raw["properties"]
    minutes = p["duration_forward"] + p["duration_backward"]
    access_seconds = 2 * prior["candidates"][0]["access_one_way_seconds"]
    latest = stamp(target + "T11:00")
    budget = 180
    planned_return = latest + timedelta(minutes=budget)
    assert sunrise < stamp(target + "T10:00") < latest < planned_return < sunset
    summary = {
        "generator": "src/10_lecco_weather_followup.py",
        "forecast_source": str(FORECAST.relative_to(ROOT)),
        "location_date_timezone_checks": "passed",
        "requested_trailhead_lon_lat": start,
        "forecast_grid_lon_lat": [r["longitude"], r["latitude"]],
        "forecast_grid_offset_km": f["forecast_grid_offset_km"],
        "forecast_grid_elevation_m": r["elevation"],
        "timezone": r["timezone"], "utc_offset_seconds": r["utc_offset_seconds"],
        "original_limits_confirmed_matches": prior["confirmed_matches"],
        "eligible_ids": prior["eligible_ids"],
        "original_assessment": "results/session_4/lecco-origin/assessment.json",
        "weather_recommendation": "Still recommend conditionally on suitable actual trail conditions",
        "start_window_local": [target + "T10:00+01:00", target + "T11:00+01:00"],
        "catalogue_duration_forward_minutes_working_interpretation": p["duration_forward"],
        "catalogue_duration_backward_minutes_working_interpretation": p["duration_backward"],
        "catalogue_moving_minutes": minutes,
        "both_access_walks_seconds": access_seconds,
        "expected_moving_minutes_with_access": minutes + access_seconds / 60,
        "uninterrupted_trail_return_window_local": [
            (stamp(target + "T10:00") + timedelta(minutes=minutes)).isoformat(),
            (latest + timedelta(minutes=minutes)).isoformat()],
        "planning_allowance_minutes": budget,
        "allowance_reason": "Judgment: allow for access, rests, slower footing and navigation; not a measured duration",
        "planned_latest_parking_return_local": planned_return.isoformat(),
        "sunrise_local": sunrise.isoformat(), "sunset_local": sunset.isoformat(),
        "sunset_margin_minutes": (sunset - planned_return).total_seconds() / 60,
        "selected_hourly": selected,
        "hourly_units": r["hourly_units"],
        "all_day_precipitation_probability_max_percent": max(h["precipitation_probability"]),
        "daily_precipitation_mm": r["daily"]["precipitation_sum"][0],
        "daily_snowfall_cm": r["daily"]["snowfall_sum"][0],
        "trail_elevation_min_max_m": [p["ele_min"], p["ele_max"]],
        "saved_passability_status": p["issues_status"],
        "choices": ["Keep every original driving and hiking limit and same-path itinerary",
                    "Use only the supplied JSON for weather and daylight",
                    "Do not turn weather advice into a geometric eligibility filter",
                    "Prefer a later morning daylight start for slightly warmer apparent temperatures",
                    "Hourly point predictions do not verify ice, old snow, wet surfaces, shade, closures or local winds",
                    "Preserve the original unknown access ascent; no parking-to-parking ascent confirmation"],
    }
    (OUT / "assessment.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    print("Location/date/timezone and daylight-budget checks passed.")
    print(f"Original confirmed count: {prior['confirmed_matches']}; weather advice remains separate.")


if __name__ == "__main__":
    main()
