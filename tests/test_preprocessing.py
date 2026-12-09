import yaml


def test_exact_feature_order_is_preserved():
    with open("configs/experiment_config.yaml", "r", encoding="utf-8") as handle:
        config = yaml.safe_load(handle)

    assert config["lstm"]["feature_order"] == [
        "traffic_intensity",
        "hour",
        "weekday",
        "month",
        "temperature",
        "wind",
        "precipitation",
        "rush_hour",
        "travel_time_freeflow",
        "traffic_factor",
        "day_type_0",
        "day_type_1",
        "day_type_2",
        "day_type_3",
    ]
