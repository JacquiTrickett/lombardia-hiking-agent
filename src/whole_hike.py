"""Calculate and check whole-hike distance and ascent from raw trail values."""

import math
from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class HikeTotals:
    route_type: str
    distance_km: float | None
    ascent_m: float | None

    def exceeds(self, max_distance_km, max_ascent_m):
        return (
            (self.distance_km is not None and self.distance_km > max_distance_km)
            or (self.ascent_m is not None and self.ascent_m > max_ascent_m)
        )


@dataclass(frozen=True)
class WholeHikeAssessment:
    status: Literal["within_limits", "over_limit", "unconfirmed"]
    scenarios: tuple[HikeTotals, ...]
    secondary_options: tuple[HikeTotals, ...] = ()


def _measurement(properties, field):
    value = properties.get(field)
    if type(value) in (int, float) and math.isfinite(value) and value >= 0:
        return value
    return None


def assess_whole_hike(properties, *, max_distance_km, max_ascent_m):
    """Assess distance and ascent using the recorded flag and a same-trail return."""
    distance = _measurement(properties, "distance")
    ascent = _measurement(properties, "ascent")
    descent = _measurement(properties, "descent")

    loop = HikeTotals("mapped loop", distance, ascent)
    out_and_back = HikeTotals(
        "same-trail out-and-back",
        None if distance is None else 2 * distance,
        None if ascent is None or descent is None else ascent + descent,
    )
    flag = properties.get("roundtrip")
    scenarios = {"yes": (loop,), "no": (out_and_back,)}.get(flag, (loop, out_and_back))
    possible = tuple(
        totals for totals in scenarios if not totals.exceeds(max_distance_km, max_ascent_m)
    )
    if not possible:
        return WholeHikeAssessment("over_limit", scenarios)

    first = possible[0]
    if flag in ("yes", "no") and first.distance_km is not None and first.ascent_m is not None:
        return WholeHikeAssessment("within_limits", scenarios)

    secondary = tuple(totals for totals in possible if totals.distance_km is not None)
    return WholeHikeAssessment("unconfirmed", scenarios, secondary)
