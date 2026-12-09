"""Validate routing artifacts and print a committed-example route summary."""

from pathlib import Path
import pickle

import networkx as nx

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    graph_path = ROOT / "models" / "dynamic_road_graph.pkl"
    if not graph_path.exists():
        raise FileNotFoundError(graph_path)

    with graph_path.open("rb") as handle:
        graph = pickle.load(handle)

    components = list(nx.connected_components(graph))
    largest = max(components, key=len)
    print(f"Nodes: {graph.number_of_nodes()}")
    print(f"Edges: {graph.number_of_edges()}")
    print(f"Connected components: {len(components)}")
    print(f"Largest component: {len(largest)}")


if __name__ == "__main__":
    main()
