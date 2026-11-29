# LIFELINE: Algorithmic Relief-Command Engine (Phase 2)

![Build & Test](https://img.shields.io/badge/Test%20Suite-38%20Passed-brightgreen)
![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Zero Dependency](https://img.shields.io/badge/Dependencies-Standard%20Library%20Only-orange)

An algorithmic decision engine designed for disaster relief logistics, routing, resource scheduling, communication intelligence, network planning, and mission optimization across all 9 LIFELINE modules (A through I).

Built by **Group 18**:
- **M. Faseeh Zafar** (Roll No. `24i-2529`)
- **Moana Hamid** (Roll No. `24i-2593`)
- **Abdullah Khan** (Roll No. `24i-2563`)

GitHub Repository: [`moanaXds/LIFELINE-Algorithmic-Relief-Command-Engine`](https://github.com/moanaXds/LIFELINE-Algorithmic-Relief-Command-Engine)

---

## 1. Problem Overview & Module Architecture

The LIFELINE relief-command engine supports both the **Phase 1 50-case Excel workbook (`cases.xlsx`, 20 sheets)** and the **Phase 2 master dataset (`master data phase 2/`, 3,622 cases)** across all 6 disaster signatures (*Delta Flood, Mountain Earthquake, Coastal Cyclone, Urban Flash Flood, Landslide Corridor, Outbreak Camp*) and hostile traps (*Cases 46–49*).

```
src/
├── config.py             # Global constants, file paths, table definitions
├── data_loader.py        # Dual CSV + pure-Python .xlsx streaming/indexed loader
├── validator.py          # Input schema, graph, wave, and domain constraint validator
├── engine.py             # CampaignCoordinator: orchestrates all 9 modules (A-I)
├── cli.py                # Unified CLI for single cases, batches, and --xlsx mode
└── algorithms/
    ├── cargo.py          # Module A: Hirschberg O(C)-space 0/1 Knapsack DP & Exact Greedy
    ├── routing.py        # Module B: Dijkstra cheapest path, BFS reachability, fewest-hops, waves
    ├── scheduling.py     # Module C: Unweighted (Greedy) & Weighted (DP + Binary Search)
    ├── dispatch.py       # Module D: Event-jumping priority queue alarm dispatch
    ├── comms.py          # Module E: KMP pattern matching, rolling Levenshtein DP, Huffman coding
    ├── network.py        # Module F: Kruskal (Union-Find) & Prim Minimum Spanning Tree
    ├── supply.py         # Module G: Rod/Drum cutting DP & Matrix-Chain Multiplication DP
    ├── np_hard.py        # Module H: Held-Karp/NN TSP, Vertex Cover, DPLL+WalkSAT, Bitset Subset Sum
    └── geometry_math.py  # Module I: Divide-and-Conquer Closest Pair & Karatsuba Multiplication
```

---

## 2. Requirements & Environment Setup

The entire engine, `.xlsx` parser, SVG chart generator, and test suite run strictly on the **Python 3 Standard Library** (Python 3.8+). No third-party packages are required.

```bash
python3 --version
```

*(Optional)* `psutil` is used for process RSS tracking in `benchmark/run_benchmarks.py`.

---

## 3. Execution Commands

### Run on Phase 2 Master Dataset (`master data phase 2/`)
```bash
python3 -m src.cli run 18-00
python3 -m src.cli run 18-47
python3 -m src.cli run 18-00 --json
python3 -m src.cli batch --tier S --limit 5
```

### Run on Phase 1 Excel Workbook (`cases.xlsx`)
```bash
python3 -m src.cli --xlsx cases.xlsx run 18-00
python3 -m src.cli --xlsx cases.xlsx batch --tier S --limit 5
```

---

## 4. Test Suite Execution (38 Tests)

```bash
python3 -m unittest discover -s tests -p "test_*.py" -v
```

- **Unit Tests (`test_unit_algorithms.py`):** Tests all 9 modules (A–I), including exact cross-multiplication tie-breaking, KMP near-miss traps, Huffman encode/decode roundtrips, Kruskal == Prim MST, DPLL 3-SAT, Bitset Subset Sum, Closest Pair vs brute force, and Karatsuba multiplication.
- **Validation Tests (`test_validation.py`):** Verifies rejection of invalid capacities, missing HQ, non-monotonic ticks, HQ/invalid targets, duplicate wave roads, and invalid 3-SAT clauses.
- **Integration Tests (`test_integration.py`):** End-to-end execution across Tiers S, M, L, Traps 46–49, and Phase 1 `cases.xlsx`.
- **Reference Tests (`test_reference.py`):** Verifies all 20 Tier S cases (`18-00`–`18-19`) in **both** `master data phase 2/` and `cases.xlsx` against `claims`, plus independent Prim MST and brute-force Closest Pair checks.
- **Fault-Injection Tests (`test_fault_injection.py`):** Tests missing cases, corrupted weights, zero service rates, disconnected networks, and empty inputs.

---

## 5. Benchmarking & Visualization

```bash
python3 -m benchmark.run_benchmarks
python3 -m benchmark.plot_results
```

Generated artifacts in `results/`:
- `results/results.csv` & `results/summary_table.txt`
- `results/runtime_scaling.svg` (Log10 scale runtime across Tiers S, M, L, X)
- `results/memory_scaling.svg` (Process RSS footprint vs crate count)
- `results/algorithm_comparison.svg` (Exact 0/1 Knapsack DP vs Greedy Ratio Heuristic)
- `results/sample_engine_output.txt` (Dashboard transcripts for `18-47`, `18-00`, and `cases.xlsx` `18-00`)

---

## 6. Algorithmic Recommendations & Limitations

### Recommendations
1. **Cargo (Module A):** Always deploy exact 0/1 Knapsack DP (Hirschberg $O(C)$ space); greedy ratio heuristics lose up to **45%** of value on Trap 47 (`18-47`).
2. **Routing (Module B):** Always use Dijkstra with location hazard penalties rather than fewest-hops BFS, which ignores severe corridor penalties.
3. **Comms (Module E):** Use KMP for linear-time pattern counting on repetitive logs (Trap 49) and Huffman coding for up to **6.43x** log compression.
4. **Hard Planning (Module H):** Use exact Held-Karp ($n \le 12$) and exact vertex cover ($n \le 14$) on Tier S, switching seamlessly to Nearest-Neighbor and Greedy Max-Degree approximation on Tiers M/L/X.

### Known Limitations
- Matrix-Chain DP ($O(n^3)$) dominates Tier L runtime ($\approx 0.8\text{–}1.6$s per case in pure Python).
- Held-Karp exact TSP is bounded to $n \le 12$ due to $O(n^2 2^n)$ exponential state growth.
