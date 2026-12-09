"""Validated wrappers around NetworkX shortest-path algorithms."""

from __future__ import annotations

from collections.abc import Hashable
import networkx as nx


def shortest_path(
    graph: nx.Graph,
    origin: Hashable,
    destination: Hashable,
    algorithm: str,
    weight: str = "dynamic_travel_time",
) -> tuple[list[Hashable], float]:
    """Return a shortest path and its weight using an identical graph and weight."""
    if not isinstance(graph, (nx.Graph, nx.DiGraph, nx.MultiGraph, nx.MultiDiGraph)):
        raise TypeError("graph must be a NetworkX graph")
    if origin not in graph or destination not in graph:
        raise nx.NodeNotFound("origin and destination must be graph nodes")

    if algorithm.lower() == "dijkstra":
        path = nx.shortest_path(graph, origin, destination, weight=weight, method="dijkstra")
    elif algorithm.lower() in {"a*", "astar", "a_star"}:
        path = nx.astar_path(graph, origin, destination, weight=weight)
    elif algorithm.lower() == "alt":
        raise NotImplementedError("ALT requires precomputed landmark distances")
    else:
        raise ValueError("algorithm must be 'dijkstra' or 'a*'")

    cost = nx.path_weight(graph, path, weight=weight)
    return path, float(cost)
