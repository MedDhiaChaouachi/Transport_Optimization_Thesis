import pytest

from src.evaluation.metrics import estimate_co2


def test_co2_uses_distance_and_emission_factor():
    assert estimate_co2(4866.03, 180.3) == pytest.approx(877.3452069)


def test_negative_distance_is_rejected():
    with pytest.raises(ValueError):
        estimate_co2(-1.0)
