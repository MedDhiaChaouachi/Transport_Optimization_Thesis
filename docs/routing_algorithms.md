# Routing algorithms

## Dijkstra

Dijkstra computes shortest paths from the origin using non-negative dynamic edge weights.

## A*

A* applies a heuristic to the same edge weights and graph. The repository does not claim a universal speed advantage.

## ALT

ALT (A*, Landmarks, Triangle inequality) preprocesses four landmark-to-node distances. Preprocessing is outside the one-query timing loop.

## Timing terminology

- ALT preprocessing time: excluded from per-query measurements and not reported.
- individual query time: one `time.perf_counter()` measurement per algorithm/query.
- total experiment duration: not reported.

Identical graph weights and 100 OD pairs are required to compare the algorithms fairly.
