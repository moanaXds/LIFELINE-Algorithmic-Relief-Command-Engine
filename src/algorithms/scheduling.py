"""
scheduling.py - Module C: Rescue window interval scheduling.

Algorithms:
1. Max Count (Unweighted Interval Scheduling):
   - Greedy algorithm sorted by earliest finish time.
   - Touching intervals are compatible: finish_1 <= start_2.
   - Time Complexity: O(W log W).
2. Max Value (Weighted Interval Scheduling):
   - Dynamic Programming with custom binary search predecessors.
   - Time Complexity: O(W log W).
"""

from typing import List, Dict, Any, Tuple


def _find_latest_compatible(finishes: List[int], upper_idx: int, start_time: int) -> int:
    """
    Binary search for the 1-based index j <= upper_idx such that
    finishes[j - 1] <= start_time. Returns 0 if none exists.
    """
    low = 0
    high = upper_idx - 1
    pred = 0
    while low <= high:
        mid = (low + high) // 2
        if finishes[mid] <= start_time:
            pred = mid + 1
            low = mid + 1
        else:
            high = mid - 1
    return pred


def solve_interval_scheduling_count(windows: List[Dict[str, Any]]) -> Tuple[int, List[int]]:
    """
    Computes maximum cardinality of non-overlapping rescue time windows.
    Touching windows are allowed (s_2 >= f_1).
    Returns (max_count, selected_window_ids).
    """
    if not windows:
        return 0, []

    sorted_w = sorted(windows, key=lambda w: (w["finish"], w["start"], w["window_id"]))

    selected = []
    last_finish = -1

    for w in sorted_w:
        if w["start"] >= last_finish:
            selected.append(w["window_id"])
            last_finish = w["finish"]

    return len(selected), selected


def solve_interval_scheduling_value(windows: List[Dict[str, Any]]) -> Tuple[int, List[int]]:
    """
    Computes maximum total value of compatible rescue time windows using DP + binary search.
    Touching windows are allowed (s_2 >= f_1).
    Returns (max_value, selected_window_ids).
    """
    if not windows:
        return 0, []

    sorted_w = sorted(windows, key=lambda w: (w["finish"], w["start"], w["window_id"]))
    n = len(sorted_w)
    finishes = [w["finish"] for w in sorted_w]

    # Precompute 1-based predecessors via binary search
    p = [0] * (n + 1)
    for i in range(1, n + 1):
        p[i] = _find_latest_compatible(finishes, i - 1, sorted_w[i - 1]["start"])

    dp = [0] * (n + 1)
    take = [False] * (n + 1)

    for i in range(1, n + 1):
        val_i = sorted_w[i - 1]["value"]
        incl = val_i + dp[p[i]]
        excl = dp[i - 1]
        if incl > excl:
            dp[i] = incl
            take[i] = True
        else:
            dp[i] = excl
            take[i] = False

    selected_ids = []
    curr = n
    while curr > 0:
        if take[curr]:
            selected_ids.append(sorted_w[curr - 1]["window_id"])
            curr = p[curr]
        else:
            curr -= 1

    selected_ids.reverse()
    return dp[n], selected_ids
