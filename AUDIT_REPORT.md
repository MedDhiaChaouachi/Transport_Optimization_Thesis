# Existing Project Audit

## Repository state

- Existing branch: `main`
- Existing remote: `https://github.com/YOUR_USERNAME/Transport_Optimization_Thesis.git`
- The remote name is a placeholder and must not be considered a confirmed publication URL.
- The working tree contained notebook, result, and script modifications before repository preparation.
- No existing branch deletion, forced push, or remote publication was performed.

## Available core files

- 11 notebooks, covering graph inspection through discussion and conclusions.
- 2 processed root CSV datasets.
- 3 saved `.keras` checkpoints in `models/`.
- 2 fitted scalers and 3 graph/mapping pickle or CSV artifact types.
- 100-query OD pairs and routing experiment outputs.
- training history and exported figures.
- four complete/subset raw-dataset directory structures and `.rar` archives.

## Verified graph state

All checked graph artifacts report 553 nodes and 550 nodes in the largest component:

| Artifact | Nodes | Edges | Components | Largest component |
|---|---:|---:|---:|---:|
| `road_graph.pkl` | 553 | 50186 | 3 | 550 |
| `dynamic_road_graph.pkl` | 553 | 49633 | 3 | 550 |
| `road_graph_dynamic.pkl` | 553 | 49633 | 3 | 550 |
| `road_graph_enriched.pkl` | 553 | 49633 | 3 | 550 |

Notebook 00 computes the largest component as 550 nodes. Notebook 09 is the final 100-query experiment and uses the largest component. Earlier 300-node language is inconsistent with the final 553-node graph artifacts and 550-node component used in the latest experiment.

## LSTM verification

The saved `models/best_lstm_model.keras` was loaded successfully and contains the requested architecture: `(24,14)` input, 64-unit LSTM, 32-unit LSTM, 16-unit ReLU dense layer, and 1-unit output. The saved architecture totals 33,185 trainable parameters.

Training history records seven epochs. Epoch 2 has the minimum validation loss in the CSV. Notebook 06 shows a 20-epoch configuration even though the verified protocol reports 50 maximum configured epochs. This discrepancy is documented and the actual history remains the source for epochs trained.

## Experimental result verification

`od_experiment_pairs.csv` contains 100 unique rows. `routing_experiments.csv` contains 100 records. Aggregated values match `algorithm_summary.csv`.

- Dijkstra mean: 378.032203 s, median 355.739503 s, mean distance 4866.030427 m, mean execution 28.588 ms, mean CO2 877.345286 g.
- A*: 378.032203 s, median 355.739503 s, mean distance 4866.030427 m, mean execution 17.076 ms, mean CO2 877.345286 g.
- ALT: 378.032203 s, median 355.739503 s, mean distance 4866.030427 m, mean execution 6.718 ms, mean CO2 877.345286 g.

## CO2 consistency

Notebook 09 uses `BASELINE_EMISSION_FACTOR = 180.3 g CO2/km`. The 100-query average distance 4866.030427 m × 180.3 g/km produces 877.345286 g, matching the committed CSV result to rounding. No code/CSV discrepancy was found.

The thesis and presentation files were not found in the workspace snapshot, so their figures or text could not be audited. An author-provided copy of both is required to verify the final written/presentation emission factor. Do not silently change the 180.3 g/km value until that source is reviewed.

## Missing dependencies and reproducibility gaps

- Licence text for complete/subset MTD redistribution was not found.
- Raw MTD preparation instructions are partly encoded in notebooks and configuration, but not as a standalone clean-data script.
- Generated sequence batch files and `.npy` adjacency files may not be fully present in the snapshot.
- CPU model, RAM, and exact historical package versions are absent.
- ALT total preprocessing time and total experiment duration are absent.
- Notebook 06 uses 20 epochs in source while the verified protocol states 50 as a maximum configured value.
- Author name, institution, and thesis/presentation sources are absent.

## Large or sensitive files

- `venv/` contains an environment and must not be committed.
- Complete and subset MTD archives/directories may be large and licence-sensitive.
- TensorFlow packages and `.keras` artifacts should not be committed as ordinary source dependencies.
- Binary graph `.pkl` and model `.keras` files require Git LFS or GitHub Releases plus checksums if publication is intended.
- `.rar` archives are excluded from the root `.gitignore` pattern.

## Secret scan

A bounded scan found no obvious API key, password, private-key, or token pattern in common text/config/notebook files. Machine-specific paths may still exist inside notebooks and must be reviewed before publication.

## Files deliberately retained

Original notebooks and result files are retained. Existing working files were not deleted or renamed. The new modules and tests supplement them but do not replace the notebooks.
