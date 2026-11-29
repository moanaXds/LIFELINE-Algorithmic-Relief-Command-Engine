"""
cargo.py - Module A: Relief cargo knapsack optimization.

Algorithms:
1. Exact 0/1 Knapsack (Hirschberg Divide-and-Conquer DP):
   - Time Complexity: O(N * C)
   - Space Complexity: O(C) (true linear space with full item reconstruction)
   - Guarantees exact optimal cargo valuation.
2. Greedy Knapsack baseline:
   - Exact cross-multiplication value/weight ratio comparison (v1*w2 vs v2*w1).
   - Ties broken by ascending crate_id per Phase 1 specification.
   - Time Complexity: O(N log N)
"""

from functools import cmp_to_key
from typing import List, Dict, Any, Tuple


def solve_01_knapsack(capacity: int, crates: List[Dict[str, Any]]) -> Tuple[int, List[int]]:
    """
    Computes exact optimal 0/1 knapsack value and selected crate IDs in O(C) space
    using Hirschberg's divide-and-conquer dynamic programming.
    """
    if capacity <= 0 or not crates:
        return 0, []

    valid_crates = [
        c for c in crates
        if isinstance(c.get("weight"), int) and 0 < c["weight"] <= capacity
        and isinstance(c.get("value"), int) and c["value"] >= 0
    ]
    if not valid_crates:
        return 0, []

    weights = [c["weight"] for c in valid_crates]
    values = [c["value"] for c in valid_crates]
    ids = [c["crate_id"] for c in valid_crates]

    def dp_row(start: int, end: int, cap: int) -> List[int]:
        dp = [0] * (cap + 1)
        for i in range(start, end):
            w = weights[i]
            v = values[i]
            if w > cap:
                continue
            for c in range(cap, w - 1, -1):
                nv = dp[c - w] + v
                if nv > dp[c]:
                    dp[c] = nv
        return dp

    def solve(start: int, end: int, cap: int) -> Tuple[int, List[int]]:
        if start >= end or cap <= 0:
            return 0, []
        if end - start == 1:
            if weights[start] <= cap:
                return values[start], [ids[start]]
            return 0, []

        mid = (start + end) // 2
        left_dp = dp_row(start, mid, cap)
        right_dp = dp_row(mid, end, cap)

        best_c = 0
        best_val = -1
        for c in range(cap + 1):
            val = left_dp[c] + right_dp[cap - c]
            if val > best_val:
                best_val = val
                best_c = c

        lv, l_ids = solve(start, mid, best_c)
        rv, r_ids = solve(mid, end, cap - best_c)
        return lv + rv, l_ids + r_ids

    return solve(0, len(valid_crates), capacity)


def solve_greedy_knapsack(capacity: int, crates: List[Dict[str, Any]]) -> Tuple[int, List[int]]:
    """
    Greedy heuristic by decreasing value-to-weight ratio using exact integer
    cross-multiplication (v1 * w2 vs v2 * w1).
    Ties broken by ascending crate_id.
    """
    if capacity <= 0 or not crates:
        return 0, []

    valid_crates = [
        c for c in crates
        if isinstance(c.get("weight"), int) and c["weight"] > 0
        and isinstance(c.get("value"), int) and c["value"] >= 0
    ]
    if not valid_crates:
        return 0, []

    def compare_crates(a: Dict[str, Any], b: Dict[str, Any]) -> int:
        # Compare a.value / a.weight vs b.value / b.weight descending
        lhs = a["value"] * b["weight"]
        rhs = b["value"] * a["weight"]
        if lhs != rhs:
            return -1 if lhs > rhs else 1
        # Tie-breaker: ascending crate_id
        if a["crate_id"] != b["crate_id"]:
            return -1 if a["crate_id"] < b["crate_id"] else 1
        return 0

    sorted_crates = sorted(valid_crates, key=cmp_to_key(compare_crates))

    total_value = 0
    rem_capacity = capacity
    selected_ids = []

    for c in sorted_crates:
        if c["weight"] <= rem_capacity:
            total_value += c["value"]
            rem_capacity -= c["weight"]
            selected_ids.append(c["crate_id"])

    return total_value, selected_ids
