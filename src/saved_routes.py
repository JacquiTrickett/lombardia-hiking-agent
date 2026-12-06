"""Read and compare the car routes in the project's saved routing evidence."""

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class SavedDrive:
    trail: dict
    road_end: dict
    metres: float
    seconds: float


def _usable_route(route):
    return all(type(value) in (float, int) and math.isfinite(value) and value >= 0
               for value in route)


def read_saved_drives(evidence, road_limit_m):
    matrix = evidence["matrix"]["response"]
    retry = evidence.get("alternative_check")
    alternatives = retry["response"] if retry is not None else None
    if matrix["code"] != "Ok" or (alternatives is not None and alternatives["code"] != "Ok"):
        raise ValueError("The saved routing responses must report success.")

    [origin] = matrix["sources"]
    [distances] = matrix["distances"]
    [durations] = matrix["durations"]
    drives, unresolved = [], []
    routes = zip(evidence["destinations"], matrix["destinations"], distances, durations, strict=True)
    for trail, road_end, metres, seconds in routes:
        if road_end is None:
            unresolved.append(trail)
            continue
        candidates = [(metres, seconds)]
        if retry is not None and trail["trail_id"] == retry["trail_id"]:
            alternative_start, alternative_end = alternatives["waypoints"]
            if (alternative_start["location"], alternative_end["location"]) != (
                origin["location"], road_end["location"]
            ):
                raise ValueError("The alternative uses different road endpoints.")
            candidates.extend((route["distance"], route["duration"]) for route in alternatives["routes"])
        candidates = [route for route in candidates if _usable_route(route)]
        if not candidates:
            unresolved.append(trail)
            continue
        suitable = [route for route in candidates if route[0] <= road_limit_m]
        selected_metres, selected_seconds = min(suitable or candidates, key=lambda route: route[1])
        drives.append(SavedDrive(trail, road_end, selected_metres, selected_seconds))
    return drives, unresolved
