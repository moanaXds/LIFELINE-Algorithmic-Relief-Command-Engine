"""
network.py - Module F: Network Planning (Minimum Spanning Tree).

Algorithms:
1. Kruskal's MST Algorithm:
   - Uses Disjoint Set Union (Union-Find) with path compression and union by rank.
   - Connects locations minimizing total cable cost across roads.
   - Time Complexity: O(E log E), Space Complexity: O(V + E).
2. Prim's MST Algorithm:
   - Priority-queue greedy expansion starting from HQ (node 0).
   - Time Complexity: O((V + E) log V), Space Complexity: O(V + E).
"""

import heapq
from collections import defaultdict
from typing import List, Dict, Any, Tuple


class UnionFind:
    """Disjoint-Set (Union-Find) data structure with path compression and rank."""
    def __init__(self, nodes: List[int]):
        self.parent = {u: u for u in nodes}
        self.rank = {u: 0 for u in nodes}

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.rank[ra] < self.rank[rb]:
            ra, rb = rb, ra
        self.parent[rb] = ra
        if self.rank[ra] == self.rank[rb]:
            self.rank[ra] += 1
        return True


def kruskal_mst(
    locations: List[Dict[str, Any]],
    roads: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Computes Minimum Spanning Tree (or Forest if disconnected) minimizing road cable cost
    using Kruskal's algorithm.
    """
    nodes = [loc["loc_id"] for loc in locations]
    if not nodes:
        return {
            "total_cable_cost": 0,
            "edge_count": 0,
            "num_locations": 0,
            "is_spanning_tree": True,
            "selected_roads": []
        }

    uf = UnionFind(nodes)
    # Sort by cable cost ascending, tie-break by road_no
    sorted_roads = sorted(roads, key=lambda r: (r.get("cable", 0), r["road_no"]))

    total_cable = 0
    selected_roads: List[int] = []

    for r in sorted_roads:
        u, v = r["u"], r["v"]
        if u in uf.parent and v in uf.parent:
            if uf.union(u, v):
                total_cable += r.get("cable", 0)
                selected_roads.append(r["road_no"])
                if len(selected_roads) == len(nodes) - 1:
                    break

    return {
        "total_cable_cost": total_cable,
        "edge_count": len(selected_roads),
        "num_locations": len(nodes),
        "is_spanning_tree": len(selected_roads) == len(nodes) - 1,
        "selected_roads": selected_roads
    }


def prim_mst(
    locations: List[Dict[str, Any]],
    roads: List[Dict[str, Any]],
    start_node: int = 0
) -> Dict[str, Any]:
    """
    Computes Minimum Spanning Tree from start_node (HQ) minimizing road cable cost
    using Prim's algorithm with a binary min-heap.
    """
    nodes = [loc["loc_id"] for loc in locations]
    if not nodes:
        return {
            "total_cable_cost": 0,
            "edge_count": 0,
            "num_locations": 0,
            "is_spanning_tree": True,
            "selected_roads": []
        }

    adj = defaultdict(list)
    for r in roads:
        cable = r.get("cable", 0)
        r_no = r["road_no"]
        adj[r["u"]].append((cable, r_no, r["v"]))
        adj[r["v"]].append((cable, r_no, r["u"]))

    root = start_node if start_node in nodes else nodes[0]
    visited = {root}
    pq: List[Tuple[int, int, int]] = []
    for cable, r_no, v in adj.get(root, []):
        heapq.heappush(pq, (cable, r_no, v))

    total_cable = 0
    selected_roads: List[int] = []

    while pq and len(visited) < len(nodes):
        cable, r_no, u = heapq.heappop(pq)
        if u in visited:
            continue
        visited.add(u)
        total_cable += cable
        selected_roads.append(r_no)

        for next_cable, next_rno, v in adj.get(u, []):
            if v not in visited:
                heapq.heappush(pq, (next_cable, next_rno, v))

    return {
        "total_cable_cost": total_cable,
        "edge_count": len(selected_roads),
        "num_locations": len(nodes),
        "is_spanning_tree": len(selected_roads) == len(nodes) - 1,
        "selected_roads": selected_roads
    }
