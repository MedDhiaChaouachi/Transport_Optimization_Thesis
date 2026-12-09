import networkx as nx

from src.routing.shortest_path import shortest_path


def test_dijkstra_and_astar_return_same_path():
    graph = nx.Graph()
    graph.add_edge("A", "B", dynamic_travel_time=1.0)
    graph.add_edge("B", "C", dynamic_travel_time=1.0)
    graph.add_edge("A", "C", dynamic_travel_time=3.0)

    dijkstra_path, dijkstra_cost = shortest_path(graph, "A", "C", "dijkstra")
    astar_path, astar_cost = shortest_path(graph, "A", "C", "a*")

    assert dijkstra_path == astar_path
    assert dijkstra_cost == astar_cost == 2.0


def test_missing_node_is_rejected():
    graph = nx.Graph()
    graph.add_edge("A", "B", dynamic_travel_time=1.0)

    try:
        shortest_path(graph, "A", "missing", "dijkstra")
    except nx.NodeNotFound:
        return
    raise AssertionError("missing node should raise nx.NodeNotFound")
