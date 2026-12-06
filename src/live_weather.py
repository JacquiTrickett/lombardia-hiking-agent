"""Fetch and save dated point forecasts for the shortlisted trailheads."""

from datetime import datetime
import json
import math
from tempfile import NamedTemporaryFile
from urllib.parse import urlencode
from urllib.request import urlopen
from zoneinfo import ZoneInfo


FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
LOCAL_ZONE = ZoneInfo("Europe/Rome")
DAILY_FIELDS = ("temperature_2m_min", "temperature_2m_max", "precipitation_probability_max",
                "precipitation_sum", "snowfall_sum", "wind_gusts_10m_max", "sunrise", "sunset")
HOURLY_FIELDS = ("apparent_temperature", "precipitation_probability", "snowfall",
                 "wind_gusts_10m", "visibility")


def request_forecasts(trailheads, hike_date, evidence_dir):
    now = datetime.now(LOCAL_ZONE)
    days_ahead = (hike_date - now.date()).days
    if not 0 <= days_ahead < 16:
        raise ValueError("The hike date is outside Open-Meteo's live forecast window (today through 15 days ahead).")

    day = hike_date.isoformat()
    longitudes, latitudes = zip(*(trail["longitude_latitude"] for trail in trailheads), strict=True)
    query = urlencode({"longitude": ",".join(map(str, longitudes)),
                       "latitude": ",".join(map(str, latitudes)),
                       "timezone": LOCAL_ZONE.key, "start_date": day, "end_date": day,
                       "daily": ",".join(DAILY_FIELDS), "hourly": ",".join(HOURLY_FIELDS)})
    url = f"{FORECAST_URL}?{query}"
    with urlopen(url, timeout=15) as result:
        response = json.load(result)

    forecasts = response if isinstance(response, list) else [response]
    if len(forecasts) != len(trailheads) or any(not isinstance(item, dict) for item in forecasts):
        raise ValueError("Open-Meteo returned an incomplete forecast response.")
    evidence = {"provider": "Open-Meteo", "url": url, "forecast_date": day,
                "retrieved_at": datetime.now(LOCAL_ZONE).isoformat(),
                "trailheads_in_response_order": trailheads, "response": response}
    evidence_dir.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=evidence_dir,
                            prefix="forecast-", suffix=".json", delete=False) as file:
        json.dump(evidence, file, ensure_ascii=False, indent=2)
        file.write("\n")
        path = file.name
    print(f"Live forecast evidence: {path}")
    print("Weather: Open-Meteo (https://open-meteo.com/en/docs), local time Europe/Rome.")
    return {trail["trail_id"]: forecast_summary(response, day)
            for trail, response in zip(trailheads, forecasts, strict=True)}


def forecast_summary(forecast, day):
    """Summarise the requested day's forecast, or mark incomplete data as unknown."""
    daily = forecast.get("daily")
    if forecast.get("timezone") != LOCAL_ZONE.key or not isinstance(daily, dict) or daily.get("time") != [day]:
        return "Weather: unknown (forecast unavailable for the requested date and time zone)."
    try:
        low, high, rain_chance, precipitation, snow, gusts, sunrise, sunset = (
            daily[field][0] for field in DAILY_FIELDS
        )
        if not all(type(value) in (float, int) and math.isfinite(value)
                   for value in (low, high, rain_chance, precipitation, snow, gusts)):
            raise ValueError("Missing daily measurement")
        dawn, dusk = (datetime.fromisoformat(value) for value in (sunrise, sunset))
        if any(stamp.date().isoformat() != day for stamp in (dawn, dusk)):
            raise ValueError("Incorrect daylight date")
    except (IndexError, KeyError, TypeError, ValueError):
        return "Weather: unknown (the forecast is missing required values)."
    return (f"Live trailhead forecast: {low:g}–{high:g} °C, precipitation chance up to "
            f"{rain_chance:g}%, {precipitation:g} mm precipitation, {snow:g} cm snowfall, "
            f"gusts up to {gusts:g} km/h, daylight {dawn:%H:%M}–{dusk:%H:%M} local.")
