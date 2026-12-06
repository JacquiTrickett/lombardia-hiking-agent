"""Distance and mapped-start helpers for the saved GeoJSON trails."""

import math


EARTH_RADIUS_KM = 6371.0088


def distance_km(start, end):
    """Measure horizontal great-circle distance between longitude/latitude pairs."""
    lon1, lat1, lon2, lat2 = map(math.radians, (*start, *end))
    a = (math.sin((lat2 - lat1) / 2) ** 2
         + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
    return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(min(1.0, a)))


def _horizontal_position(point):
    if len(point) >= 2:
        lon, lat = point[:2]
        if type(lon) in (float, int) and type(lat) in (float, int):
            if -180 <= lon <= 180 and -90 <= lat <= 90:
                return lon, lat
    return None


def mapped_start(record):
    """Use a named origin and continuously ordered segments as start evidence."""
    origin = record["properties"].get("from")
    geometry = record["geometry"]
    if not isinstance(origin, str) or not any(character.isalnum() for character in origin):
        return None
    if geometry.get("type") != "MultiLineString":
        return None

    segments = geometry["coordinates"]
    if not segments or any(len(segment) < 2 for segment in segments):
        return None
    endpoints = [
        (_horizontal_position(segment[0]), _horizontal_position(segment[-1]))
        for segment in segments
    ]
    if any(start is None or end is None for start, end in endpoints):
        return None
    if any(previous[1] != following[0] for previous, following in zip(endpoints, endpoints[1:])):
        return None
    return endpoints[0][0]
