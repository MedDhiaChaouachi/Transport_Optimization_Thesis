# Experimental and training results

The CSV and figure files in this directory are the source-of-truth outputs already produced by the original notebooks. They must not be replaced with illustrative values.

Key files:

- `algorithm_summary.csv`: 100-query aggregate routing statistics.
- `routing_experiments.csv`: per-query routing measurements.
- `od_experiment_pairs.csv`: the 100 origin-destination pairs.
- `algorithm_comparison.csv`: five-intermediate-stop comparison.
- `training_history.csv`: seven recorded training epochs.

## Verified aggregate values

| Algorithm | Mean travel time | Median travel time | Mean distance | Mean execution time | Mean CO2 |
|---|---:|---:|---:|---:|---:|
| Dijkstra | 378.032 s | 355.740 s | 4866.03 m | 28.588 ms | 877.345 g |
| A* | 378.032 s | 355.740 s | 4866.03 m | 17.076 ms | 877.345 g |
| ALT | 378.032 s | 355.740 s | 4866.03 m | 6.718 ms | 877.345 g |

The CO2 estimates use 180.3 g CO2/km in the committed notebook. CO2 is estimated after route selection and is not optimized directly.
