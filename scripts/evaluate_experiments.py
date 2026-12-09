"""Validate and summarize the committed 100-query routing results."""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def main() -> None:
    pairs = pd.read_csv(RESULTS / "od_experiment_pairs.csv")
    routing = pd.read_csv(RESULTS / "routing_experiments.csv")
    summary = pd.read_csv(RESULTS / "algorithm_summary.csv")

    if len(pairs) != 100:
        raise ValueError(f"Expected 100 OD pairs, found {len(pairs)}")
    if len(routing) != 100:
        raise ValueError(f"Expected 100 routing records, found {len(routing)}")
    if pairs[["origin", "destination"]].duplicated().any():
        raise ValueError("Duplicate origin-destination pairs found")

    print("Verified OD pairs:", len(pairs))
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
