"""Post-routing distance and CO2 estimation utilities."""

from __future__ import annotations


def estimate_co2(distance_m: float, emission_factor_g_per_km: float = 180.3) -> float:
    """Estimate route CO2 in grams using a constant distance-based factor."""
    if distance_m < 0:
        raise ValueError("distance_m must be non-negative")
    if emission_factor_g_per_km < 0:
        raise ValueError("emission_factor_g_per_km must be non-negative")
    return (distance_m / 1000.0) * emission_factor_g_per_km
