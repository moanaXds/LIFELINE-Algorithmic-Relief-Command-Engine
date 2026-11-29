"""
routing.py - Module B: Evacuation routing, reachable locations, fewest-road paths, and closure waves.

Algorithms:
1. Dijkstra's Algorithm:
   - Finds cheapest route cost and path taking into account road minutes and destination node penalty.
   - Cost(u -> v) = road.minutes + location[v].penalty.
   - Time Complexity: O((V + E) log V).
2. Fewest-Hops BFS:
   - Finds shortest path in terms of number of traversed road hops.
   - Finds the minimum cost among all fewest-hop paths via layered BFS + DAG DP.
   - Time Complexity: O(V + E).
3. Reachable Locations & Closure Wave Analysis:
   - Evaluates pre-closure reachable locations from HQ and tracks target reachability across waves.
"""

from collections import deque, defaultdict
import heapq
from typing import List, Dict, Any, Tuple, Optional, Set


def build_graph(locations: List[Dict[str, Any]], roads: List[Dict[str, Any]], closed_roads: Optional[Set[int]] = None):
    """
    Builds adjacency lists and penalty maps.
    closed_roads is a set of road_no values to exclude.
    """
    if closed_roads is None:
        closed_roads = set()

    penalties = {loc["loc_id"]: loc.get("penalty", 0) for loc in locations}
    adj = defaultdict(list)

    for r in roads:
        r_no = r["road_no"]
        if r_no in closed_roads:
            continue
        u, v = r["u"], r["v"]
        minutes = r["minutes"]
        cable = r.get("cable", 0)
        adj[u].append((v, minutes, cable, r_no))
        adj[v].append((u, minutes, cable, r_no))

    return adj, penalties


def bfs_reachable_locations(
    source: int,
    adj: Dict[int, List[Tuple[int, int, int, int]]],
    valid_nodes: Optional[Set[int]] = None
) -> List[int]:
    """
    Computes all locations reachable from source using Breadth-First Search.
    Returns sorted list of reachable loc_ids.
    """
    if valid_nodes is not None and source not in valid_nodes:
        return []

    visited = {source}
    q = deque([source])
    while q:
        u = q.popleft()
        for v, _, _, _ in adj.get(u, []):
            if v not in visited:
                visited.add(v)
                q.append(v)
    return sorted(visited)


def dijkstra_cheapest_path(
    source: int,
    target: int,
    adj: Dict[int, List[Tuple[int, int, int, int]]],
    penalties: Dict[int, int]
) -> Tuple[int, List[int]]:
    """
    Computes minimum cost route from source to target.
    Edge traversal cost u -> v: minutes + penalties[v].
    Returns (min_cost, path_of_node_ids).
    """
    if source == target:
        return 0, [source]

    dist = {source: 0}
    parent: Dict[int, Optional[int]] = {source: None}
    pq = [(0, source)]

    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        if u == target:
            break

        for v, minutes, cable, r_no in adj.get(u, []):
            cost = d + minutes + penalties.get(v, 0)
            if v not in dist or cost < dist[v]:
                dist[v] = cost
                parent[v] = u
                heapq.heappush(pq, (cost, v))

    if target not in dist:
        return float("inf"), []

    path = []
    curr: Optional[int] = target
    while curr is not None:
        path.append(curr)
        curr = parent[curr]
    path.reverse()
    return dist[target], path


def fewest_hops_path(
    source: int,
    target: int,
    adj: Dict[int, List[Tuple[int, int, int, int]]],
    penalties: Dict[int, int]
) -> Tuple[int, int, List[int]]:
    """
    Finds the shortest hop path (minimum number of roads) and among all such
    shortest hop paths, finds the one with minimum weighted travel cost.
    Returns (min_hops, min_cost_among_min_hops, path).
    """
    if source == target:
        return 0, 0, [source]

    # 1. BFS to find hop distance to all reachable nodes up to target depth
    q = deque([source])
    hops = {source: 0}

    while q:
        u = q.popleft()
        if u == target:
            break
        for v, minutes, cable, r_no in adj.get(u, []):
            if v not in hops:
                hops[v] = hops[u] + 1
                q.append(v)

    if target not in hops:
        return float("inf"), float("inf"), []

    target_hops = hops[target]

    # 2. DP over shortest-hop DAG: dp[h][u] = min cost to reach u in h hops
    dp: Dict[int, Dict[int, int]] = {0: {source: 0}}
    parent: Dict[int, Dict[int, Optional[int]]] = {0: {source: None}}

    for h in range(target_hops):
        dp[h + 1] = {}
        parent[h + 1] = {}
        for u, cost in dp[h].items():
            for v, minutes, cable, r_no in adj.get(u, []):
                if hops.get(v) == h + 1:
                    edge_cost = minutes + penalties.get(v, 0)
                    total_c = cost + edge_cost
                    if v not in dp[h + 1] or total_c < dp[h + 1][v]:
                        dp[h + 1][v] = total_c
                        parent[h + 1][v] = u

    best_cost = dp[target_hops].get(target, float("inf"))
    if best_cost == float("inf"):
        return float("inf"), float("inf"), []

    path = [target]
    curr = target
    for h in range(target_hops, 0, -1):
        curr = parent[h][curr]
        path.append(curr)
    path.reverse()

    return target_hops, best_cost, path


def evaluate_closure_waves(
    locations: List[Dict[str, Any]],
    roads: List[Dict[str, Any]],
    waves: List[Dict[str, Any]],
    targets: List[int]
) -> List[Dict[str, Any]]:
    """
    Simulates closure waves sequentially and tracks reachability of target relief shelters.
    """
    valid_nodes = {loc["loc_id"] for loc in locations}
    if 0 not in valid_nodes:
        return []

    waves_by_no = defaultdict(list)
    for w in waves:
        waves_by_no[w["wave_no"]].append(w["road_no"])

    closed_so_far: Set[int] = set()
    wave_reports = []

    for w_no in sorted(waves_by_no.keys()):
        closed_in_this_wave = set(waves_by_no[w_no])
        closed_so_far.update(closed_in_this_wave)

        adj, _ = build_graph(locations, roads, closed_roads=closed_so_far)
        reachable_list = bfs_reachable_locations(0, adj, valid_nodes=valid_nodes)
        visited = set(reachable_list)

        reachability = {t: (t in visited) for t in targets}
        wave_reports.append({
            "wave_no": w_no,
            "closed_roads_count": len(closed_in_this_wave),
            "total_closed_roads": len(closed_so_far),
            "reachable_nodes_count": len(visited),
            "targets_reachable": reachability,
            "all_targets_safe": all(reachability.values())
        })

    return wave_reports
