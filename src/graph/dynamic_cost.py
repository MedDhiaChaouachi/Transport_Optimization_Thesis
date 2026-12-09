"""Dynamic edge-cost calculations used by the routing experiments."""

from __future__ import annotations


def congestion_factor(mean_predicted_traffic: float, scaling_parameter: float) -> float:
    """Calculate the project's operational traffic scaling factor.

    This is not a calibrated BPR capacity ratio.
    """
    if mean_predicted_traffic < 0:
        raise ValueError("mean_predicted_traffic must be non-negative")
    if scaling_parameter < 0:
        raise ValueError("scaling_parameter must be non-negative")
    return 1.0 + scaling_parameter * mean_predicted_traffic
