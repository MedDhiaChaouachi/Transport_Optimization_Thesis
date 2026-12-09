# Methodology

## Pipeline

1. Clean historical traffic observations and sensor metadata.
2. Create chronologically ordered train/validation/test partitions.
3. Generate 24-hour sequences with 14 features.
4. Train and restore the best LSTM checkpoint.
5. Predict scalar traffic intensity for routing sensors.
6. Transfer predictions to graph nodes through saved mappings.
7. Compute dynamic edge travel times.
8. Execute Dijkstra, A*, and ALT on identical OD pairs.
9. Record route time, distance, and baseline CO2 estimates.

## Feature order

The exact order is traffic intensity, hour, weekday, month, temperature, wind, precipitation, rush hour, free-flow travel time, traffic factor, and four day-type indicators.

## Dynamic weight limitation

The scaling parameter in `1 + s × mean traffic` is an operational coefficient. It is not a calibrated capacity ratio and should not be interpreted as BPR theory.
