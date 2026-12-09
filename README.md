# Predictive Transport Flow Optimization

**Predictive Transport Flow Optimization: A Hybrid Machine Learning and Operations Research Approach for an Agile and Decarbonized Supply Chain**

This repository contains a historical-data research pipeline for the Madrid road network. It combines a Long Short-Term Memory (LSTM) traffic-intensity forecast with NetworkX graph routing, then compares Dijkstra, A*, and ALT over fixed origin–destination experiments. It does not model live traffic, real-time navigation, or a Vehicle Routing Problem (VRP).

## Research problem and motivation

Urban traffic routing depends on travel conditions that vary by time, location, and road context. The project studies whether predicted traffic intensity can be transferred from traffic sensors to road-network nodes and subsequently used as a dynamic edge-cost signal for shortest-path search. The post-routing CO2 value is an estimate for comparison; it is not an optimization objective.

## Scope

The project covers:

1. historical Madrid traffic preprocessing;
2. hourly traffic-intensity forecasting with an LSTM;
3. sensor-to-road-node mapping;
4. weighted dynamic road graph construction;
5. Dijkstra, A*, and ALT shortest paths;
6. route distance and baseline CO2 estimation;
7. 100 fixed origin–destination queries and a five-intermediate-stop case study.

The project does **not** model customer demand, vehicle capacity, delivery time windows, fleet scheduling, multi-vehicle routing, or live traffic control. It is a shortest-path study, with a separate fixed-sequence route example.

## Dataset

The original source is the Madrid Traffic Dataset (MTD), including historical traffic observations and sensor metadata. The repository does not establish a redistributable licence for the raw MTD files. Their complete contents are therefore not assumed to be publishable. See [data/README.md](data/README.md) and obtain the dataset from the official source permitted for your use.

The checked-in processed datasets include:

- `data/clean_transport_data.csv`
- `data/final_transport_data.csv`

The raw dataset directories and archive files are preserved locally but should be redistributed only if the licence permits it.

## Architecture

```text
historical MTD observations
        ↓
preprocessing and feature engineering
        ↓
24 × 14 traffic sequences → LSTM → scalar traffic prediction
        ↓
sensor-to-node mappings
        ↓
dynamic road graph edge weights
        ↓
Dijkstra / A* / ALT shortest paths
        ↓
distance + baseline CO2 estimation
```

## Methodology

### Preprocessing and sequence generation

Observations are ordered chronologically and split 70%/15%/15% for training, validation, and testing to reduce temporal leakage. Notebook 05 generates sequences of 24 observations. The exact 14-feature input order is:

1. `traffic_intensity`
2. `hour`
3. `weekday`
4. `month`
5. `temperature`
6. `wind`
7. `precipitation`
8. `rush_hour`
9. `travel_time_freeflow`
10. `traffic_factor`
11. `day_type_0`
12. `day_type_1`
13. `day_type_2`
14. `day_type_3`

The target is `traffic_intensity`. Do not reorder these features or substitute a different feature vector; the saved checkpoint and scalers depend on this order.

### LSTM configuration

The verified `best_lstm_model.keras` architecture is:

| Component | Configuration |
|---|---|
| Input | 24 time steps, 14 features |
| LSTM 1 | 64 units, return sequences |
| Dropout 1 | 20% |
| LSTM 2 | 32 units |
| Dropout 2 | 20% |
| Dense | 16 units, ReLU |
| Output | 1 unit |
| Optimizer | Adam |
| Loss | MSE |
| Initial learning rate | 0.001 |
| Learning-rate reduction | factor 0.5, patience 3, minimum 1 × 10⁻⁶ |
| Batch size | 256 |
| Maximum configured epochs | 50 in the verified protocol; notebook 06 contains 20 in its displayed configuration |
| Recorded training | 7 epochs |
| Best validation-loss epoch | epoch 2 (1-based) |
| Best validation loss | approximately 3.0091 × 10⁻⁶ |

The saved model is `models/best_lstm_model.keras`. Training history is at `results/training_history.csv`. The recorded learning rate is 0.0005 from epoch 5. Normalized MSE/MAE/RMSE values from model training must not be confused with MAE or RMSE after inverse scaling to the original traffic scale.

### Graph construction and dynamic costs

Graph artifacts contain 553 graph nodes, 49633/50186 edges depending on the artifact, and three connected components; the largest component contains 550 nodes. The final experimental protocol selects origin–destination pairs from that largest component.

Predicted traffic intensity is mapped from sensors to graph nodes. For an edge `(u,v)`, a mean predicted traffic value is calculated from the endpoint sensor predictions and applied to the free-flow edge time:

\[
\text{congestion factor}=1+s\,\text{mean predicted traffic}
\]

\[
\text{dynamic travel time}=\text{free-flow time}\times\text{congestion factor}
\]

Here `s` is a project operational scaling parameter. It is **not** a calibrated Bureau of Public Roads (BPR) capacity ratio. The project does not claim that the value was calibrated against empirical capacity-flow relationships.

### Shortest-path formulation

For graph `G=(V,E)`, edge weight `w(u,v)`, origin `s`, and destination `t`:

\[
\min_{P \in \mathcal P(s,t)} \sum_{(u,v)\in P} w(u,v)
\]

Dijkstra is a non-negative-weight shortest-path method. A* uses the same graph and weight with a heuristic. ALT uses precomputed landmark distances and shortest-path lower bounds.

All algorithms use the same dynamic edge weights and OD pairs.

## Experimental protocol

- 100 unique origin–destination pairs;
- selected randomly from the largest 550-node connected component;
- Python `random` and NumPy seeded with 42;
- Dijkstra, A*, and ALT run on the same pairs;
- one `time.perf_counter()` measurement per algorithm per query;
- no repeated measurements or warm-up period documented;
- four ALT landmarks;
- ALT landmark preprocessing occurs before the per-query loop;
- ALT preprocessing is excluded from reported query execution times;
- total ALT preprocessing and total experiment duration are not reported.

Environment:

- Windows native environment;
- Python 3.13.6;
- NetworkX routing;
- GPU not used for routing.

CPU model, RAM capacity, exact library versions, and total ALT preprocessing duration remain undocumented.

## Verified 100-query results

Source: `results/routing_experiments.csv` and `results/algorithm_summary.csv`.

| Algorithm | Mean travel time | Median travel time | Mean distance | Mean execution time | Mean CO2 estimate |
|---|---:|---:|---:|---:|---:|
| Dijkstra | 378.032 s | 355.740 s | 4866.03 m | 28.588 ms | 877.345 g |
| A* | 378.032 s | 355.740 s | 4866.03 m | 17.076 ms | 877.345 g |
| ALT | 378.032 s | 355.740 s | 4866.03 m | 6.718 ms | 877.345 g |

The OD pairs are in `results/od_experiment_pairs.csv`. These timings are measurements for this reported experiment only and are not universal algorithm rankings.

## Five-intermediate-stop example

The fixed sensor sequence is:

`3397 → 3619 → 4251 → 4327 → 4710 → 4717 → 4205`

The corresponding graph-node path is:

`1 → 80 → 340 → 378 → 535 → 538 → 313 → 317`

The route has five intermediate stops and seven edges:

- distance: 7.238 km;
- dynamic travel time: 624.298 s;
- Dijkstra execution: 55.608 ms;
- A* execution: 28.056 ms;
- ALT execution: 10.929 ms.

All three algorithms returned the same path and dynamic cost in this example.

## CO2 estimation

The notebook uses a constant baseline passenger-vehicle factor of 180.3 g CO2/km. For route distance `d` in metres:

\[
CO_2(g)=d/1000 \times 180.3
\]

CO2 is estimated only after a route is selected. Dijkstra, A*, and ALT minimize dynamic travel time and do not optimize CO2 directly. This is not lifecycle analysis or an empirically calibrated vehicle-emission model. Vehicle type, fuel, traffic-speed effects, gradients, and occupancy are not modeled.

## Installation

A Windows Python 3.13 environment is the closest match to the recorded setup:

```powershell
py -3.13 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

TensorFlow and other pinned versions were not fully recorded. The `requirements.txt` ranges are reproducibility guidance rather than historical package-lock evidence.

## Data preparation

1. Obtain the MTD only through a source permitted by its licence.
2. Place raw inputs under `data/raw/` and processed outputs under `data/processed/`.
3. Run the preprocessing notebook 02 and feature notebook 03.
4. Run notebook 05 to create 24-step sequence batches.
5. Keep the exact 14-feature order in `configs/experiment_config.yaml`.

## Training and routing instructions

The original notebooks are the executable research source:

- `notebooks/05_prepare_sequences.ipynb`: sequence creation.
- `notebooks/06_lstm_traffic_forecasting.ipynb`: LSTM training and evaluation.
- `notebooks/07_graph_construction.ipynb`: graph construction.
- `notebooks/08_dynamic_route_optimization_final.ipynb`: dynamic costs and route examples.
- `notebooks/09_Experimental_Evaluation_and_Sustainable_Route_Optimization.ipynb`: 100-query evaluation.

The 100-query aggregate can be validated without retraining:

```powershell
python scripts/evaluate_experiments.py
python -m pytest tests -q
```

The original notebook workflow also loads `models/best_lstm_model.keras`, scalar scalers, sensor/node mappings, and graph `.pkl` artifacts.

## Reproduction status

A clean-clone end-to-end reproduction is not yet documented as fully complete. The archived raw MTD and sequence/adjacency dependencies must be checked against the licence and restored before every notebook can execute. The committed experiment CSV files allow summary and consistency validation independently of retraining.

## Repository structure

```text
predictive-transport-flow-optimization/
├── README.md
├── LICENSE
├── CITATION.cff
├── requirements.txt
├── environment.yml
├── configs/experiment_config.yaml
├── data/
├── models/
├── notebooks/
├── results/
├── scripts/
├── src/
├── tests/
└── docs/
```

## Limitations and future work

- historical rather than live traffic evaluation;
- missing hardware and dependency details prevent exact timing reproduction;
- no calibrated vehicle or road capacity model;
- CO2 estimate is distance-based and representative rather than measured;
- ALT preprocessing, warm-up, and repeated-measurement effects are not documented;
- a fixed 550-node component excludes disconnected locations;
- raw MTD redistribution remains licence-dependent.

Future work could add explicit environmental configuration, dependency locking, calibrated congestion parameters, sensitivity analysis, full timing metadata, and a clean sequence-generation pipeline.

## Citation

```bibtex
@misc{transport_optimization_thesis,
  title={Predictive Transport Flow Optimization: A Hybrid Machine Learning and Operations Research Approach for an Agile and Decarbonized Supply Chain},
  year={2026},
  note={Master's research project using the Madrid Traffic Dataset}
}
```

See [CITATION.cff](CITATION.cff). Dataset citation details should be added exactly as required by the official MTD licence/provider.

## Academic context

This repository is a Master's research project. Author name, institution, thesis title, and final graduation date are not present in the repository snapshot and should be added before final academic publication.
