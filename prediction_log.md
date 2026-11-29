# LIFELINE Relief-Command Engine: Prediction Log & Performance Analysis

**Project:** LIFELINE Algorithmic Relief-Command Engine (Phase 2)  
**Group:** 18 (`M. Faseeh Zafar 24i-2529`, `Moana Hamid 24i-2593`, `Abdullah Khan 24i-2563`)  
**Datasets Verified:** Phase 1 `cases.xlsx` (50 cases) & Phase 2 `master_release_v1` (`master data phase 2/`, 3,622 cases)

---

## 1. Initial Complexity Expectations vs. Actual Empirical Performance (Modules A–I)

| Module | Decision Problem | Selected Algorithm | Theoretical Time | Theoretical Space | Expected Bottleneck Tier | Actual Measured Behavior |
|---|---|---|---|---|---|---|
| **A. Relief Inventory** | 0/1 Knapsack Optimization | Hirschberg Divide-and-Conquer DP + Exact Cross-Mult Greedy | $O(N \cdot C)$ (DP), $O(N \log N)$ (Greedy) | $O(C)$ | Tier L / X ($N \ge 1500$) | True $O(C)$ space kept `18-40` total peak heap under 3.9 MB and ran in ~0.51s; Greedy ran in $<2$ ms. |
| **B. Route Planning** | Cheapest, Reachable, Fewest-Road Paths | Dijkstra (`heapq`) + Layered BFS + DAG DP | $O((V + E) \log V)$ | $O(V + E)$ | Tier X (Trap 48, $V=2500$) | Completed in $<15$ ms across all tiers, including Trap 48 (diameter $\ge 500$ hops). |
| **C. Rescue Scheduling** | Max Compatible Windows (Count & Value) | Earliest-Finish Greedy + Weighted DP (Binary Search) | $O(W \log W)$ | $O(W)$ | Tier L ($W \ge 2500$) | Under 20 ms for $W=2,539$ windows using custom binary search predecessor lookup. |
| **D. Emergency Queue** | Priority Alarm Processing | Min-Heap Priority Queue with Event-Jumping | $O(A \log A)$ | $O(A)$ | Tier L ($A \ge 4500$) | Under 25 ms across all tiers; event-jumping prevents slowdowns on sparse/huge ticks. |
| **E. Radio Logs** | Pattern Matching, Edit Distance, Huffman | KMP + Rolling Levenshtein DP + Huffman Min-Heap | $O(\|T\| + \|P\|)$ + $O(\|A\|\|B\|)$ + $O(\|T\| + K\log K)$ | $O(\min(\|A\|,\|B\|))$ | Tier X (Trap 49, $\|T\| \approx 100\text{k}$) | KMP eliminated backtracking on Trap 49; Huffman achieved **6.432x** compression vs ASCII on Trap 49 (`18-49`) and **2.09x** on Outbreak Camp. |
| **F. Network Planning** | Minimum Spanning Tree (Cable Cost) | Kruskal's MST (Union-Find w/ Path Compression) | $O(E \log E)$ | $O(V + E)$ | Tier L / X ($E \approx 5000$) | Verified against Prim's MST (`prim_mst`); completed in $<10$ ms across all tiers. |
| **G. Chains & Cuts** | Matrix-Chain Mult & Rod/Drum Cutting | Classic Tabular DP ($O(n^3)$ & $O(L^2)$) | $O(n^3)$ + $O(L^2)$ | $O(n^2) + O(L)$ | Tier L ($n \approx 300, L \approx 2000$) | **Primary CPU hotspot.** Hoisting loop invariants reduced Tier L total runtime by >2x (from 3.36s down to 1.60s on `18-40`). |
| **H. Hard Planning** | TSP, Vertex Cover, 3-SAT, Subset Sum | Held-Karp / NN TSP; Exact / Greedy Cover; DPLL+WalkSAT; Bitset DP | $O(n^2 2^n)$ / $O(n^2)$; $O(R \cdot T / 64)$ | $O(n 2^n)$ / $O(n)$ | Tier S Held-Karp; M/L/X 3-SAT | Bitset Subset Sum solved all 50 `rations_target` instances in $<2$ ms; DPLL solved all 50 Group 18 3-SAT instances without reading planted answers. |
| **I. Nearest Sites & Checksums** | Closest Pair & Large Integer Multiply | Divide-and-Conquer Closest Pair + Karatsuba | $O(n \log n)$ + $O(d^{1.585})$ | $O(n) + O(d)$ | Tier L ($n \le 500$, $d \le 512$) | Closest Pair matched $O(n^2)$ brute force across all 50 cases; Karatsuba matched exact integer products. |

---

## 2. Empirical Benchmark Data Summary (Directly from `results/results.csv`)

```
Case ID  | Tier | Scenario             | Crates | Exec (ms)  | RSS (MB) | Cargo Opt | Gap  | MST Cable
--------------------------------------------------------------------------------------------------
18-00    | S    | Delta Flood          | 11     | 1.76       | 92.05    | 358       | 0    | 446
18-01    | S    | Mountain Earthquake  | 10     | 1.45       | 92.09    | 272       | 0    | 456
18-02    | S    | Coastal Cyclone      | 17     | 2.15       | 92.10    | 580       | 14   | 204
18-03    | S    | Urban Flash Flood    | 10     | 2.27       | 92.16    | 269       | 0    | 327
18-04    | S    | Landslide Corridor   | 9      | 4.17       | 92.32    | 177       | 10   | 416
18-20    | M    | Coastal Cyclone      | 148    | 30.38      | 92.49    | 3674      | 0    | 4151
18-21    | M    | Urban Flash Flood    | 113    | 65.51      | 95.24    | 2154      | 8    | 2957
18-22    | M    | Landslide Corridor   | 61     | 27.40      | 94.95    | 1672      | 2    | 6778
18-23    | M    | Outbreak Camp        | 139    | 29.93      | 94.96    | 2906      | 1    | 4344
18-24    | M    | Delta Flood          | 42     | 53.80      | 96.54    | 1200      | 1    | 4476
18-40    | L    | Landslide Corridor   | 1441   | 1597.45    | 96.85    | 16642     | 0    | 33700
18-41    | L    | Outbreak Camp        | 1193   | 905.89     | 96.85    | 23248     | 0    | 51120
18-42    | L    | Delta Flood          | 1024   | 863.44     | 96.85    | 20030     | 0    | 23737
18-43    | L    | Mountain Earthquake  | 714    | 782.11     | 96.85    | 12002     | 6    | 67061
18-44    | L    | Coastal Cyclone      | 593    | 474.35     | 96.85    | 11271     | 5    | 35818
18-46    | X    | Landslide Corridor   | 1679   | 1244.93    | 96.85    | 50613     | 0    | 82091
18-47    | X    | Outbreak Camp        | 20     | 861.39     | 97.06    | 200       | 90   | 38491
18-48    | X    | Delta Flood          | 1208   | 681.66     | 97.06    | 11581     | 5    | 87225
18-49    | X    | Mountain Earthquake  | 1072   | 799.51     | 97.06    | 11079     | 0    | 69167
```

---

## 3. Key Anomalies Observed & Root-Cause Diagnoses

### Anomaly 1: `tracemalloc` Profiling Overhead & RSS Delta Noise
- **Symptom:** Wrapping `run_case` inside Python's `tracemalloc` caused a $25\times$ runtime slowdown on $O(n^3)$ Matrix-Chain loops, while subtracting `rss_before` from `rss_after` produced noisy `0.01 MB` plateaus due to CPython's pymalloc arena reuse.
- **Resolution:** Separated timing measurements (clean run with `gc.collect()`) from heap profiling, and switched `memory_scaling.svg` to plot actual Process Resident Set Size (`rss_mb` via `psutil`), which stays flat between **92.05 MB and 97.06 MB** across all tiers thanks to Hirschberg's $O(C)$-space 0/1 Knapsack.

### Anomaly 2: Greedy Tie-Breaking Spec Divergence (`18-21`)
- **Symptom:** Initially, `18-21` reported a greedy gap of `0` when ties were broken by `value` descending.
- **Diagnosis:** Phase 1 rules specify breaking equal value-per-kg ties using exact integer cross-multiplication (`v1 * w2 == v2 * w1`) and ascending `crate_id`.
- **Resolution:** Implementing exact cross-multiplication and ascending `crate_id` tie-breaking exposed the true greedy gap of **8** on `18-21` (`2154` vs `2146`).

### Anomaly 3: Hostile Trap 47 (45% Optimality Loss) & Trap 49 (6.43x Huffman Compression)
- **Trap 47 (`18-47`):** Greedy ratio selection picks a deceptive 16 kg / 100-value item, leaving 14 kg unused and achieving only **110** vs DP optimum **200** (a 45% loss).
- **Trap 49 (`18-49`):** 96% repeated `'A'` characters yield a **6.432x** Huffman compression ratio (1.24 bits/symbol vs 8-bit ASCII), while KMP processes all 6 near-miss patterns in linear $O(|T|+|P|)$ time.
