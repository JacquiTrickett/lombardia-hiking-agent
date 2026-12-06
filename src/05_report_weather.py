"""Reproduce the trailhead forecast table from the saved guided-run response."""

import json
from pathlib import Path

from trail_geometry import distance_km


ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "results" / "session_3" / "guided" / "05_weather_evidence.json"
HOURS = (9, 10, 11, 12, 13, 14, 15, 16)


def main():
    evidence = json.loads(EVIDENCE.read_text(encoding="utf-8"))
    forecast = evidence["response"]
    day = evidence["forecast_date"]
    if forecast["timezone"] != "Europe/Rome" or forecast["daily"]["time"] != [day]:
        raise SystemExit("The saved forecast date or timezone does not match the request.")

    start = evidence["requested_start"]
    grid_gap = distance_km(
        (start["longitude"], start["latitude"]),
        (forecast["longitude"], forecast["latitude"]),
    )
    daily = {field: values[0] for field, values in forecast["daily"].items()}
    hourly = forecast["hourly"]
    indexes = [hourly["time"].index(f"{day}T{hour:02d}:00") for hour in HOURS]

    print("# Session 3 guided run · San Giorgio weather assessment")
    print()
    print(f"Forecast for **{evidence['trail_name']}** on **{day}**, local time "
          f"(`{forecast['timezone']}`). Open-Meteo was retrieved at {evidence['retrieved_at']}.")
    print("Source: `05_weather_evidence.json`. Script: `src/05_report_weather.py`. "
          "[Open-Meteo forecast definitions](https://open-meteo.com/en/docs)")
    print()
    print(f"The requested point was the documented trailhead ({start['latitude']:.6f}° N, "
          f"{start['longitude']:.6f}° E). The returned model point was "
          f"{grid_gap:.2f} km away at an elevation of {forecast['elevation']:g} m.")
    print()
    print(f"Daily forecast: {daily['temperature_2m_min']:g} to {daily['temperature_2m_max']:g} °C, "
          f"{daily['precipitation_sum']:g} mm precipitation, "
          f"peak gusts {daily['wind_gusts_10m_max']:g} km/h, "
          f"sunrise {daily['sunrise'][-5:]} and sunset {daily['sunset'][-5:]}.")
    print()
    print("| Local time | Air °C | Feels like °C | Precipitation chance | Gusts (km/h) | Visibility (km) |")
    print("| --- | ---: | ---: | ---: | ---: | ---: |")
    for index in indexes:
        print(f"| {hourly['time'][index][-5:]} | {hourly['temperature_2m'][index]:g} | "
              f"{hourly['apparent_temperature'][index]:g} | "
              f"{hourly['precipitation_probability'][index]:g}% | "
              f"{hourly['wind_gusts_10m'][index]:g} | {hourly['visibility'][index] / 1000:.2f} |")
    print()
    print("## Regional and alert context")
    print()
    for source in evidence["official_context"]:
        print(f"- {source['paraphrase']} [{source['source']}]({source['url']})")
    print()
    print("## Effect on the recommendation")
    print()
    print("San Giorgio remains the sole trail that passed the catalogue and driving filters. "
          "The forecast favors a late-morning start around 10:00–12:00. That window is dry "
          "in the saved forecast and visibility is better than later in the afternoon. "
          "The daily low dips below freezing, so early shaded surfaces could still be slippery. "
          "This is a forecast at one model point. Trail surface conditions and Sunday's "
          "official alert status should be checked again before departure.")


if __name__ == "__main__":
    main()
