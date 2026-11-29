"""
run_benchmarks.py - Empirical benchmarking harness for LIFELINE Relief-Command Engine.

Measures across all 9 modules (A through I):
- Total execution time, validation time, and decision module runtime.
- Process Resident Set Size (RSS MB) via psutil.
- Performance scaling across Tiers (S, M, L, X) and disaster scenarios.
- Algorithmic trade-offs: DP Knapsack vs. Greedy Knapsack; Held-Karp vs. Nearest Neighbor.
Outputs:
- results/results.csv
- results/summary_table.txt
"""

import gc
import os
import time
import csv
import psutil

from src.engine import CampaignCoordinator
from src.data_loader import DataLoader
from src.config import RESULTS_DIR


def run_benchmarks():
    print("=" * 74)
    print(" STARTING EMPIRICAL BENCHMARKING SUITE (ALL 9 MODULES A-I)")
    print("=" * 74)

    loader = DataLoader()
    print("Preloading Group 18 cases into memory for clean, reproducible measurement...")
    loader.preload_group_cases("18-")
    coordinator = CampaignCoordinator(data_loader=loader)

    selected_cases = [
        # Tier S
        "18-00", "18-01", "18-02", "18-03", "18-04",
        # Tier M
        "18-20", "18-21", "18-22", "18-23", "18-24",
        # Tier L
        "18-40", "18-41", "18-42", "18-43", "18-44",
        # Tier X (Hostile traps 46-49)
        "18-46", "18-47", "18-48", "18-49"
    ]

    results = []
    process = psutil.Process(os.getpid())

    for cid in selected_cases:
        gc.collect()
        t0 = time.perf_counter()
        res = coordinator.run_case(cid)
        total_time_ms = (time.perf_counter() - t0) * 1000
        rss_mb = process.memory_info().rss / (1024 * 1024)

        tier = res["tier"]
        scenario = res["scenario"]["name"]
        load_ms = res["timings_ms"]["load"]
        exec_ms = res["timings_ms"]["execution"]

        cargo = res["cargo_module"]
        sched = res["scheduling_module"]
        net = res["network_module"]
        comms = res["comms_module"]
        np_m = res["np_hard_module"]
        nc = res["nearest_checksums_module"]

        row = {
            "case_id": cid,
            "tier": tier,
            "scenario": scenario,
            "crates_count": cargo["num_crates"],
            "total_time_ms": round(total_time_ms, 2),
            "load_time_ms": load_ms,
            "exec_time_ms": exec_ms,
            "rss_mb": round(rss_mb, 2),
            "opt_cargo": cargo["optimal_value"],
            "greedy_cargo": cargo["greedy_value"],
            "greedy_gap": cargo["greedy_gap"],
            "win_count": sched["max_count"],
            "win_val": sched["max_value"],
            "mst_cable_cost": net["total_cable_cost"],
            "huffman_ratio": comms["huffman"]["compression_ratio_vs_ascii"],
            "tour_len": np_m["tour_length"],
            "tour_method": np_m["tour_method"],
            "sat_method": np_m["sat_method"],
            "closest_euc_dist": nc["closest_pair_euclidean"]["distance"]
        }
        results.append(row)
        print(
            f"[{cid:5s} | Tier {tier:1s} | {scenario:20s}] "
            f"Exec: {exec_ms:7.2f} ms | RSS: {rss_mb:6.2f} MB | "
            f"CargoGap: {cargo['greedy_gap']:2d} | MST: {net['total_cable_cost']:5d}"
        )

    csv_file = os.path.join(RESULTS_DIR, "results.csv")
    fieldnames = list(results[0].keys())
    with open(csv_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)
    print(f"\n[+] Raw metrics saved directly to {csv_file}")

    summary_file = os.path.join(RESULTS_DIR, "summary_table.txt")
    with open(summary_file, "w", encoding="utf-8") as f:
        f.write(
            f"{'Case ID':<8} | {'Tier':<4} | {'Scenario':<20} | {'Crates':<6} | "
            f"{'Exec (ms)':<10} | {'RSS (MB)':<8} | {'Cargo Opt':<9} | {'Gap':<4} | {'MST Cable':<9}\n"
        )
        f.write("-" * 98 + "\n")
        for r in results:
            f.write(
                f"{r['case_id']:<8} | {r['tier']:<4} | {r['scenario']:<20} | {r['crates_count']:<6} | "
                f"{r['exec_time_ms']:<10.2f} | {r['rss_mb']:<8.2f} | {r['opt_cargo']:<9} | "
                f"{r['greedy_gap']:<4} | {r['mst_cable_cost']:<9}\n"
            )
    print(f"[+] Summary table saved to {summary_file}")

    return results


if __name__ == "__main__":
    run_benchmarks()
