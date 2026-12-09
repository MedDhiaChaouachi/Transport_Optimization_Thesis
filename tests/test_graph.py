import pytest

from src.graph.dynamic_cost import congestion_factor


def test_congestion_factor_is_one_plus_scaled_traffic():
    assert congestion_factor(100.0, 0.01) == pytest.approx(2.0)


def test_congestion_factor_rejects_negative_inputs():
    with pytest.raises(ValueError):
        congestion_factor(-1.0, 0.01)
