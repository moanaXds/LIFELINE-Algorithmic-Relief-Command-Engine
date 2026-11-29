# LIFELINE Relief-Command Engine: Phase 2 Final Project Report

**Course:** Design and Analysis of Algorithms (DAA)  
**Project:** LIFELINE: Algorithmic Relief-Command Engine (Phase 2)  
**Group:** 18 — M. Faseeh Zafar (`24i-2529`), Moana Hamid (`24i-2593`), Abdullah Khan (`24i-2563`)  
**Repository:** [`https://github.com/moanaXds/LIFELINE-Algorithmic-Relief-Command-Engine`](https://github.com/moanaXds/LIFELINE-Algorithmic-Relief-Command-Engine)

---

## 1. Executive Summary

Building on our validated Phase 1 generator and validator (`cases.xlsx`, 50 cases `18-00` to `18-49`), Phase 2 delivers the complete **LIFELINE Relief-Command Engine**: a zero-third-party Python system integrating all **nine algorithmic modules (A through I)** across both the Phase 1 20-sheet Excel workbook (`cases.xlsx`) and the Phase 2 cross-group master dataset (`master_release_v1`, 3,622 cases).

Following a full engineering audit, every module was verified, missing components (Huffman coding in Module E, Minimum Spanning Tree in Module F, Closest Pair & Karatsuba in Module I, and real 3-SAT/Subset-Sum/Vertex-Cover solvers in Module H) were implemented from first principles, and all 38 automated tests pass with 100% agreement against Tier S reference claims.

---

## 2. System Architecture

```
  [cases.xlsx (20 sheets)] / [master data phase 2/*.csv (3,622 cases)]
                                  │
                                  ▼
                       DataLoader (src/data_loader.py)
                                  │
                                  ▼
                       CaseValidator (src/validator.py)
                                  │
                                  ▼
                    CampaignCoordinator (src/engine.py)
        ┌──────────┬──────────┬──────────┬──────────┬──────────┐
        ▼          ▼          ▼          ▼          ▼          ▼
    [Mod A/B]  [Mod C/D]   [Mod E]    [Mod F]    [Mod G]   [Mod H/I]
    Knapsack   Interval   KMP, Edit   Kruskal    Matrix    TSP, SAT,
    Dijkstra   Priority   Distance,   & Prim     Chain &   SubsetSum,
    BFS/Waves   Queue     Huffman      MST      Drum Cut   ClosestPair,
                                                           Karatsuba
```

---

## 3. Module Implementations & Complexity

| Module | Problem | Implemented Algorithms | Time Complexity | Space Complexity |
|---|---|---|---|---|
| **A. Relief Inventory** | 0/1 Knapsack | Hirschberg Divide-and-Conquer DP; Exact cross-multiplication Greedy (`crate_id` tie-break) | $O(N \cdot C)$ / $O(N \log N)$ | $O(C)$ |
| **B. Route Planning** | Evacuation Routing | Dijkstra (`heapq`), BFS Reachable Locations, Layered BFS + DAG DP Fewest-Hops, Closure Waves | $O((V + E) \log V)$ | $O(V + E)$ |
| **C. Rescue Scheduling** | Interval Scheduling | Greedy Earliest-Finish (count); Weighted DP with custom Binary Search (value) | $O(W \log W)$ | $O(W)$ |
| **D. Emergency Queue** | Incident Dispatch | Min-Heap Priority Queue with sparse-tick Event-Jumping | $O(A \log A)$ | $O(A)$ |
| **E. Radio Logs** | Comms Intelligence | KMP overlapping matcher, 2-row rolling Levenshtein DP, Min-Heap Huffman Coding | $O(\|T\|+\|P\|)$, $O(\|A\|\|B\|)$, $O(\|T\|+K\log K)$ | $O(\min(\|A\|,\|B\|))$ |
| **F. Network Planning** | Minimum Spanning Tree | Kruskal's MST (Union-Find w/ path compression & rank) & Prim's MST | $O(E \log E)$ / $O((V+E)\log V)$ | $O(V + E)$ |
| **G. Chains & Cuts** | Supply Optimization | Rod/Drum Cutting DP; Iterative-reconstruction Matrix-Chain DP | $O(L^2)$ / $O(n^3)$ | $O(L)$ / $O(n^2)$ |
| **H. Hard Planning** | Combinatorial Solvers | Held-Karp ($n \le 12$) / Nearest-Neighbor TSP; Exact / Greedy Vertex Cover; DPLL+WalkSAT 3-SAT; Bitset DP Subset Sum | $O(n^2 2^n)$ / $O(n^2)$; $O(R \cdot T / 64)$ | $O(n 2^n)$ / $O(n)$ |
| **I. Nearest Sites & Checksums** | Geometry & Big-Int | Divide-and-Conquer Closest Pair (Euclidean & Manhattan); Karatsuba Large Integer Multiplication | $O(n \log n)$ / $O(d^{1.585})$ | $O(n)$ / $O(d)$ |

---

## 4. Testing Methodology & Verification Results

All **38 automated tests** in `tests/` execute in 30.4 seconds with **0 failures**:
- **Unit Tests (`test_unit_algorithms.py`):** 15 tests covering all 9 modules, including exact tie-breaking, Huffman lossless roundtrips, KMP on Trap 49 strings, Kruskal vs Prim MST, DPLL 3-SAT, Subset Sum, Closest Pair vs brute force, and Karatsuba identities.
- **Validation Tests (`test_validation.py`):** 7 tests verifying rejection of negative weights, capacity overflows, missing HQ, decreasing alarm ticks, HQ targets, duplicate wave closures, and repeated 3-SAT literals.
- **Integration Tests (`test_integration.py`):** 3 end-to-end tests across `master data phase 2/` (Tiers S, M, L, Traps 46–49) and Phase 1 `cases.xlsx`.
- **Reference Tests (`test_reference.py`):** 3 tests verifying all 20 Tier S cases (`18-00` to `18-19`) in **both** `cases.xlsx` and `master data phase 2/` against authoritative `claims`, plus Prim MST and brute-force Closest Pair cross-checks.
- **Fault-Injection Tests (`test_fault_injection.py`):** 5 tests covering missing cases, empty tables, disconnected networks, and invalid parameters.

---

## 5. Empirical Evaluation (`results/results.csv`)

Benchmarked across 19 Group 18 cases spanning Tiers S, M, L, and Hostile Traps X (`18-46`–`18-49`):
- **Tier S (`18-00`–`18-04`):** `1.45 – 4.17 ms` execution, `92.05 – 92.32 MB` RSS.
- **Tier M (`18-20`–`18-24`):** `27.40 – 65.51 ms` execution, `92.49 – 96.54 MB` RSS.
- **Tier L (`18-40`–`18-44`):** `474.35 – 1597.45 ms` execution, `96.85 MB` RSS.
- **Tier X Traps (`18-46`–`18-49`):** `681.66 – 1244.93 ms` execution, `96.85 – 97.06 MB` RSS.
  - **Trap 47 (`18-47`):** Greedy achieved 110 vs DP optimum 200 (**90-point / 45% optimality gap**).
  - **Trap 49 (`18-49`):** Huffman achieved **6.432x** compression vs 8-bit ASCII; KMP scanned the 96k+ log without quadratic backtracking.

---

## 6. Final Recommendations

1. Always use exact $O(C)$-space 0/1 Knapsack DP for relief cargo allocation; greedy heuristics fail severely under tight capacities (45% loss in Trap 47).
2. Always route using hazard-penalized Dijkstra rather than fewest-hops BFS to avoid high-penalty disaster corridors.
3. Use KMP + Huffman coding for radio intelligence to guarantee linear-time pattern detection and high compression on repetitive logs.
4. Keep adaptive thresholds on NP-hard modules (Held-Karp $\le 12$, exact Vertex Cover $\le 14$) with deterministic polynomial approximations above threshold.
