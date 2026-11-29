"""
np_hard.py - Module H: Hard Planning (TSP, Vertex Cover, 3-SAT, Subset Sum).

Algorithms:
1. Manhattan TSP Tour:
   - Held-Karp exact DP for small site counts (n <= 12): O(n^2 * 2^n).
   - Nearest-Neighbor greedy heuristic for larger scales: O(n^2).
2. Sensor Vertex Cover:
   - Exact subset enumeration for Tier S (n <= 14).
   - Greedy degree-based / 2-approximation vertex cover for larger graphs (M/L/X).
3. 3-SAT Solver & Verifier:
   - DPLL backtracking solver with unit propagation and WalkSAT bounded fallback.
   - O(m) linear verification of boolean switch assignments.
4. Subset Sum Solver & Verifier (Rations):
   - Exact bitset dynamic programming solver with item reconstruction.
   - O(R) verification of target ration sums.
"""

import itertools
import random
from collections import defaultdict
from typing import List, Dict, Any, Tuple, Optional, Set


def manhattan_distance(p1: Tuple[int, int], p2: Tuple[int, int]) -> int:
    return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])


def held_karp_tsp(sites: List[Tuple[int, int]]) -> Tuple[int, List[int]]:
    """
    Computes exact minimum Manhattan closed tour using Held-Karp DP.
    Sites start at index 0 and return to 0.
    """
    n = len(sites)
    if n == 0:
        return 0, []
    if n == 1:
        return 0, [0]
    if n == 2:
        d = manhattan_distance(sites[0], sites[1])
        return 2 * d, [0, 1]

    dist = [[manhattan_distance(sites[i], sites[j]) for j in range(n)] for i in range(n)]
    memo: Dict[Tuple[int, int], Tuple[int, Optional[int]]] = {}
    full_mask = (1 << n) - 1

    def visit(mask: int, u: int) -> Tuple[int, Optional[int]]:
        if mask == full_mask:
            return dist[u][0], 0
        state = (mask, u)
        if state in memo:
            return memo[state]

        best_cost = float("inf")
        best_next = None

        for v in range(n):
            if not (mask & (1 << v)):
                c, _ = visit(mask | (1 << v), v)
                total = dist[u][v] + c
                if total < best_cost:
                    best_cost = total
                    best_next = v

        memo[state] = (best_cost, best_next)
        return best_cost, best_next

    cost, _ = visit(1, 0)

    tour = [0]
    curr = 0
    mask = 1
    while mask != full_mask:
        _, next_node = memo.get((mask, curr), (0, None))
        if next_node is None:
            break
        tour.append(next_node)
        mask |= (1 << next_node)
        curr = next_node

    return cost, tour


def nearest_neighbor_tsp(sites: List[Tuple[int, int]]) -> Tuple[int, List[int]]:
    """
    Computes greedy nearest neighbor Manhattan tour starting from site 0.
    Ties broken by smaller site index.
    """
    n = len(sites)
    if n == 0:
        return 0, []
    if n == 1:
        return 0, [0]

    visited = [False] * n
    visited[0] = True
    curr = 0
    tour = [0]
    total_len = 0

    for _ in range(n - 1):
        best_d = float("inf")
        best_v = None
        cx, cy = sites[curr]
        for v in range(n):
            if not visited[v]:
                d = abs(cx - sites[v][0]) + abs(cy - sites[v][1])
                if d < best_d:
                    best_d = d
                    best_v = v

        visited[best_v] = True
        total_len += best_d
        curr = best_v
        tour.append(best_v)

    total_len += manhattan_distance(sites[curr], sites[0])
    return total_len, tour


def solve_min_vertex_cover_exact(num_nodes: int, edges: List[Tuple[int, int]]) -> Tuple[int, List[int]]:
    """
    Computes exact minimum vertex cover size and node set for small graphs.
    """
    if not edges:
        return 0, []

    edge_masks = [(1 << u) | (1 << v) for u, v in edges]

    for k in range(1, num_nodes + 1):
        for comb in itertools.combinations(range(num_nodes), k):
            c_mask = 0
            for node in comb:
                c_mask |= (1 << node)
            if all((c_mask & em) for em in edge_masks):
                return k, list(comb)

    return num_nodes, list(range(num_nodes))


def solve_vertex_cover_approx(num_nodes: int, edges: List[Tuple[int, int]]) -> Tuple[int, List[int]]:
    """
    Computes a valid vertex cover on larger graphs using a greedy maximum-degree
    heuristic (selecting highest-degree uncovered vertex iteratively).
    Guarantees 100% edge coverage in O((V + E) log V) / O(V + E).
    """
    if not edges:
        return 0, []

    adj: Dict[int, Set[int]] = defaultdict(set)
    remaining_edges = set()
    for u, v in edges:
        if u != v:
            edge = (min(u, v), max(u, v))
            remaining_edges.add(edge)
            adj[u].add(v)
            adj[v].add(u)

    cover: List[int] = []
    while remaining_edges:
        # Pick vertex covering the most remaining edges
        best_node = max(adj.keys(), key=lambda x: (len(adj[x]), -x))
        if len(adj[best_node]) == 0:
            break
        cover.append(best_node)
        neighbors = list(adj[best_node])
        for nb in neighbors:
            edge = (min(best_node, nb), max(best_node, nb))
            remaining_edges.discard(edge)
            adj[nb].discard(best_node)
        adj[best_node].clear()

    return len(cover), sorted(cover)


def verify_3sat_assignment(
    rules: List[Dict[str, Any]],
    planted_switches: Dict[int, int]
) -> Tuple[bool, int, List[int]]:
    """
    Verifies boolean 3-SAT rules against switch assignments.
    Switch j: 1 is True, 0 is False.
    """
    violated = []
    for r in rules:
        r_no = r["rule_no"]
        lits = [r["lit_1"], r["lit_2"], r["lit_3"]]
        clause_true = False
        for lit in lits:
            sw = abs(lit)
            val = planted_switches.get(sw, 0)
            if (lit > 0 and val == 1) or (lit < 0 and val == 0):
                clause_true = True
                break
        if not clause_true:
            violated.append(r_no)

    satisfied_count = len(rules) - len(violated)
    return len(violated) == 0, satisfied_count, violated


def solve_3sat(num_vars: int, rules: List[Dict[str, Any]], seed: int = 18) -> Tuple[bool, Dict[int, int], str]:
    """
    Solves a 3-SAT formula using DPLL with unit propagation, falling back to
    deterministic WalkSAT if backtracking budget is exceeded on hard ratios.
    Returns (is_satisfied, assignment_dict, method_used).
    """
    if not rules:
        return True, {v: 0 for v in range(1, num_vars + 1)}, "DPLL"

    clauses = [[r["lit_1"], r["lit_2"], r["lit_3"]] for r in rules]

    # Phase 1: Bounded DPLL with unit propagation
    steps = [0]
    max_dpll_steps = 8000

    def dpll(curr_clauses: List[List[int]], assign: Dict[int, int]) -> Optional[Dict[int, int]]:
        steps[0] += 1
        if steps[0] > max_dpll_steps:
            return None

        # Unit propagation loop
        changed = True
        while changed:
            changed = False
            new_clauses = []
            for cl in curr_clauses:
                sat = False
                unassigned = []
                for lit in cl:
                    var = abs(lit)
                    if var in assign:
                        if (lit > 0 and assign[var] == 1) or (lit < 0 and assign[var] == 0):
                            sat = True
                            break
                    else:
                        unassigned.append(lit)
                if sat:
                    continue
                if not unassigned:
                    return None  # conflict
                if len(unassigned) == 1:
                    ulit = unassigned[0]
                    assign[abs(ulit)] = 1 if ulit > 0 else 0
                    changed = True
                else:
                    new_clauses.append(unassigned)
            curr_clauses = new_clauses
            if not curr_clauses:
                for v in range(1, num_vars + 1):
                    assign.setdefault(v, 0)
                return assign

        # Choose most frequent unassigned literal
        var_counts: Dict[int, int] = defaultdict(int)
        for cl in curr_clauses:
            for lit in cl:
                var_counts[abs(lit)] += 1
        branch_var = max(var_counts.keys(), key=lambda v: var_counts[v])

        for val in (1, 0):
            if steps[0] > max_dpll_steps:
                return None
            next_assign = dict(assign)
            next_assign[branch_var] = val
            res = dpll(curr_clauses, next_assign)
            if res is not None:
                return res
        return None

    dpll_res = dpll(clauses, {})
    if dpll_res is not None:
        return True, dpll_res, "DPLL"

    # Phase 2: Deterministic WalkSAT fallback for large/hard 3-SAT instances
    rng = random.Random(seed)
    assign = {v: rng.randint(0, 1) for v in range(1, num_vars + 1)}

    for _ in range(40000):
        unsat = []
        for cl in clauses:
            if not any((lit > 0 and assign[abs(lit)] == 1) or (lit < 0 and assign[abs(lit)] == 0) for lit in cl):
                unsat.append(cl)
        if not unsat:
            return True, assign, "WalkSAT"

        clause = rng.choice(unsat)
        if rng.random() < 0.45:
            chosen_var = abs(rng.choice(clause))
        else:
            # Pick variable in clause minimizing newly broken clauses
            best_var = abs(clause[0])
            best_breaks = len(clauses) + 1
            for lit in clause:
                v = abs(lit)
                assign[v] ^= 1
                breaks = sum(
                    1 for c in clauses
                    if not any((l > 0 and assign[abs(l)] == 1) or (l < 0 and assign[abs(l)] == 0) for l in c)
                )
                assign[v] ^= 1
                if breaks < best_breaks:
                    best_breaks = breaks
                    best_var = v
            chosen_var = best_var
        assign[chosen_var] ^= 1

    ok, _, _ = verify_3sat_assignment(rules, assign)
    return ok, assign, "WalkSAT"


def solve_subset_sum(rations: List[Dict[str, Any]], target: int) -> Tuple[bool, int, List[int]]:
    """
    Solves exact Subset Sum over ration values using bitset dynamic programming
    without inspecting the 'planted' column.
    Returns (found, sum_achieved, selected_item_ids).
    """
    if target == 0:
        return True, 0, []
    if target < 0 or not rations:
        return False, 0, []

    valid = [(r["item"], r["value"]) for r in rations if isinstance(r.get("value"), int) and 0 < r["value"] <= target]
    if not valid:
        return False, 0, []

    # Bitset DP up to target (fast & exact in Python big-ints)
    mask = (1 << (target + 1)) - 1
    reachable = 1
    history: List[int] = []

    for _, val in valid:
        history.append(reachable)
        reachable = (reachable | (reachable << val)) & mask
        if (reachable >> target) & 1:
            # Early stop: fill remaining history length only up to this index
            break

    if not ((reachable >> target) & 1):
        return False, 0, []

    selected: List[int] = []
    rem = target
    for idx in range(len(history) - 1, -1, -1):
        if rem == 0:
            break
        item_id, val = valid[idx]
        prev_reach = history[idx]
        if not ((prev_reach >> rem) & 1):
            selected.append(item_id)
            rem -= val

    selected.reverse()
    return True, target, selected


def verify_rations_subset(
    rations: List[Dict[str, Any]],
    target: int
) -> Tuple[bool, int, List[int]]:
    """
    Verifies that the sum of items flagged as planted equals the target rations.
    Returns (matches_target, total_sum, planted_items).
    """
    planted_items = [r["item"] for r in rations if r.get("planted", 0) == 1]
    total_sum = sum(r["value"] for r in rations if r.get("planted", 0) == 1)
    return total_sum == target, total_sum, planted_items
