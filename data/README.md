# Data

The repository preserves processed and raw MTD-related files already present in this project. Redistribution of the complete Madrid Traffic Dataset remains subject to its licence. If redistribution is not permitted or licence terms are uncertain, users should obtain the data from the official dataset provider and follow the preparation notes below.

## Included

- `clean_transport_data.csv`: cleaned transport observations used by the analysis pipeline.
- `final_transport_data.csv`: final processed transport dataset.
- `Complete dataset/`: original complete-dataset download contents when present.
- `Subset dataset/`: subset download contents when present.

## Not assumed

Sequence batch `.npy` files and adjacency `.npy` files referenced by notebooks may not be present in this snapshot. Do not assume every notebook can execute from a clean clone until those dependencies are restored or reconstructed.

## Preparation

1. Obtain the Madrid Traffic Dataset under the applicable licence.
2. Place raw files under `data/raw/` without committing redistributed restricted data.
3. Reproduce notebook 02 preprocessing and notebook 03 feature engineering.
4. Generate 24-step sequence batches with notebook 05.
5. Use the 14-feature order documented in `configs/experiment_config.yaml`.
