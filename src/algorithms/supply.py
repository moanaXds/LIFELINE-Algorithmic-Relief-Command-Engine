"""
supply.py - Module G: Chains and Cuts (Matrix-Chain Multiplication & Rod/Drum Cutting).

Algorithms:
1. Rod/Drum Cutting (Unbounded Knapsack):
   - Computes maximum revenue for cutting a drum of length L into standard segments.
   - Time Complexity: O(L^2), Space Complexity: O(L).
2. Matrix-Chain Multiplication (Pipeline Dims):
   - Dynamic Programming for optimal parenthesization of pipeline processing stages.
   - Time Complexity: O(n^3), Space Complexity: O(n^2).
"""

from typing import List, Dict, Tuple


def solve_drum_cutting(drum_len: int, prices: Dict[int, int]) -> Tuple[int, List[int]]:
    """
    Solves integer rod cutting for drum length L using dynamic programming.
    Returns (max_revenue, cuts_list).
    """
    if drum_len <= 0 or not prices:
        return 0, []

    dp = [0] * (drum_len + 1)
    choice = [0] * (drum_len + 1)

    for j in range(1, drum_len + 1):
        best_val = 0
        best_cut = 0
        for i in range(1, j + 1):
            p = prices.get(i)
            if p is not None:
                val = p + dp[j - i]
                if val > best_val:
                    best_val = val
                    best_cut = i
        dp[j] = best_val
        choice[j] = best_cut

    cuts = []
    curr = drum_len
    while curr > 0 and choice[curr] > 0:
        c = choice[curr]
        cuts.append(c)
        curr -= c

    return dp[drum_len], cuts


def solve_matrix_chain_multiplication(dims: List[int]) -> Tuple[int, str]:
    """
    Computes optimal matrix chain multiplication order for dimensions p_0, p_1, ..., p_n.
    Number of matrices is n = len(dims) - 1.
    Uses iterative parenthesization reconstruction to avoid recursion depth limits.
    Returns (min_multiplications, optimal_parens_string).
    """
    n = len(dims) - 1
    if n <= 0:
        return 0, ""
    if n == 1:
        return 0, "A0"

    m = [[0] * n for _ in range(n)]
    s = [[0] * n for _ in range(n)]

    for chain_len in range(2, n + 1):
        for i in range(n - chain_len + 1):
            j = i + chain_len - 1
            best_cost = float("inf")
            best_k = i
            d_ij = dims[i] * dims[j + 1]
            m_i = m[i]
            for k in range(i, j):
                q = m_i[k] + m[k + 1][j] + d_ij * dims[k + 1]
                if q < best_cost:
                    best_cost = q
                    best_k = k
            m_i[j] = best_cost
            s[i][j] = best_k

    # Iterative parenthesization reconstruction
    tokens: List[str] = []
    stack: List[Tuple[str, int, int]] = [("NODE", 0, n - 1)]
    while stack:
        action, left, right = stack.pop()
        if action == "STR":
            tokens.append(str(left))
        elif left == right:
            tokens.append(f"A{left}")
        else:
            k = s[left][right]
            stack.append(("STR", ")", 0))
            stack.append(("NODE", k + 1, right))
            stack.append(("STR", " x ", 0))
            stack.append(("NODE", left, k))
            stack.append(("STR", "(", 0))

    return m[0][n - 1], "".join(tokens)
