"""Request and archive a fresh car route table for documented road destinations."""

from datetime import datetime, timezone
import json
from tempfile import NamedTemporaryFile
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from saved_routes import read_saved_drives
from trail_geometry import distance_km


TABLE_URL = "https://routing.openstreetmap.de/routed-car/table/v1/driving/"
# Keep road snaps close to the provided origin and the documented road endpoint.
MAX_SNAP_KM = 0.1


def coordinates(longitude_latitude):
    try:
        longitude, latitude = map(float, longitude_latitude)
    except (TypeError, ValueError):
        raise ValueError("Provide longitude and latitude as two decimal coordinates.") from None
    if not (-180 <= longitude <= 180 and -90 <= latitude <= 90):
        raise ValueError("Longitude must be between −180 and 180 and latitude between −90 and 90.")
    return longitude, latitude


def _near_road_point(waypoint, requested):
    position = waypoint.get("location") if isinstance(waypoint, dict) else None
    if not isinstance(position, list):
        return False
    try:
        return distance_km(coordinates(position), requested) <= MAX_SNAP_KM
    except ValueError:
        return False


def request_drives(origin, destinations, road_limit_m, evidence_dir):
    """Use one on-demand request for all supplied destinations, with no fallback geometry."""
    start = coordinates(origin["longitude_latitude"])
    targets = [coordinates(destination["longitude_latitude"]) for destination in destinations]
    positions = ";".join(f"{longitude:.7f},{latitude:.7f}" for longitude, latitude in [start, *targets])
    query = urlencode({"sources": "0", "destinations": ";".join(map(str, range(1, len(targets) + 1))),
                       "annotations": "distance,duration"})
    url = f"{TABLE_URL}{positions}?{query}"
    request = Request(url, headers={"User-Agent": "LombardiaHikingAgent/1.0 (Bocconi coursework)"})
    with urlopen(request, timeout=15) as result:
        response = json.load(result)

    evidence = {"provider": "FOSSGIS OSRM using OpenStreetMap", "origin": origin,
                "destinations": destinations,
                "matrix": {"url": url, "retrieved_at": datetime.now(timezone.utc).isoformat(),
                           "response": response}}
    evidence_dir.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=evidence_dir,
                            prefix="routing-", suffix=".json", delete=False) as file:
        json.dump(evidence, file, ensure_ascii=False, indent=2)
        file.write("\n")
        path = file.name
    print(f"Live routing evidence: {path}")
    print("Routing: FOSSGIS OSRM (https://routing.openstreetmap.de/about.html). "
          "© OpenStreetMap contributors (https://www.openstreetmap.org/copyright). "
          "Fix the map: https://www.openstreetmap.org/.")

    if not isinstance(response, dict) or response.get("code") != "Ok":
        raise ValueError("The provider could not calculate a car-routing table.")
    sources = response.get("sources")
    if not isinstance(sources, list) or len(sources) != 1 or not _near_road_point(sources[0], start):
        raise ValueError("The provider could not connect the starting point to a nearby road. Use a road-accessible map pin.")
    endpoints = response.get("destinations")
    if not isinstance(endpoints, list) or len(endpoints) != len(targets):
        raise ValueError("The provider returned an incomplete list of road endpoints.")

    # Keep the archived response intact and mark distant road snaps as unresolved.
    matrix = dict(response, destinations=[waypoint if _near_road_point(waypoint, point) else None
                                         for waypoint, point in zip(endpoints, targets, strict=True)])
    try:
        return read_saved_drives(dict(evidence, matrix={"response": matrix}), road_limit_m)
    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("The provider returned an invalid driving distance or time table.") from error
