"""
cli.py - Command Line Interface for LIFELINE Relief-Command Engine.

Commands:
- run <case_id>: Executes single case and prints comprehensive relief dashboard.
- batch --tier <tier> --limit <n>: Runs multiple cases matching tier.
Supports both master_release_v1 CSV directory and Phase 1 cases.xlsx (--xlsx).
"""

import argparse
import json
from src.engine import CampaignCoordinator
from src.data_loader import DataLoader


def main():
    parser = argparse.ArgumentParser(description="LIFELINE Relief-Command Engine CLI")
    parser.add_argument("--xlsx", help="Optional path to Phase 1 cases.xlsx workbook", default=None)
    subparsers = parser.add_subparsers(dest="command", help="Sub-commands")

    run_parser = subparsers.add_parser("run", help="Run relief engine on a single case")
    run_parser.add_argument("case_id", help="Case ID (e.g. 18-00)")
    run_parser.add_argument("--json", action="store_true", help="Output raw JSON")

    batch_parser = subparsers.add_parser("batch", help="Run a batch of cases")
    batch_parser.add_argument("--tier", choices=["S", "M", "L", "X"], help="Filter by tier")
    batch_parser.add_argument("--limit", type=int, default=10, help="Max cases to run")

    args = parser.parse_args()

    loader = DataLoader(xlsx_path=args.xlsx) if args.xlsx else DataLoader()
    coord = CampaignCoordinator(data_loader=loader)

    if args.command == "run":
        result = coord.run_case(args.case_id)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print_dashboard(result)
    elif args.command == "batch":
        all_cases = loader.list_cases()
        if args.tier:
            all_cases = [c for c in all_cases if c["tier"] == args.tier]
        selected = all_cases[:args.limit]
        print(f"Running batch of {len(selected)} cases...")
        for c in selected:
            cid = c["case_id"]
            res = coord.run_case(cid)
            status = res.get("status")
            total_time = res.get("timings_ms", {}).get("total", 0)
            print(f"Case {cid} ({res.get('tier')}, {res.get('scenario', {}).get('name')}) -> {status} in {total_time}ms")
    else:
        parser.print_help()


def print_dashboard(res: dict):
    if res.get("status") != "SUCCESS":
        print(f"[-] Execution Failed: {res.get('status')}")
        for err in res.get("errors", []):
            print(f"    * {err}")
        return

    print("=" * 74)
    print(f" LIFELINE RELIEF-COMMAND DASHBOARD | CASE: {res['case_id']}")
    print(f" Tier: {res['tier']} | Scenario: {res['scenario']['name']} (ID {res['scenario']['id']})")
    print(f" Execution: Total {res['timings_ms']['total']} ms (Load: {res['timings_ms']['load']} ms, Exec: {res['timings_ms']['execution']} ms)")
    print("=" * 74)

    # Module A: Cargo
    cg = res["cargo_module"]
    print(f"[Module A: Relief Inventory] Capacity: {cg['capacity']} kg | Crates: {cg['num_crates']}")
    print(f"  * Optimal 0/1 Knapsack Value : {cg['optimal_value']}")
    print(f"  * Greedy Baseline Value      : {cg['greedy_value']} (Gap: {cg['greedy_gap']})")
    print(f"  * Crates Selected Count      : {len(cg['selected_crates'])}")

    # Module B: Routing
    rt = res["routing_module"]
    print(f"[Module B: Route Planning] Reachable from HQ: {rt['reachable_locations_count']}/{rt['total_locations']} | Targets: {rt['targets']}")
    for tgt, rinfo in rt["routes"].items():
        print(f"  * Target {tgt} -> Cheapest Cost: {rinfo['cheapest_cost']} | Fewest-Hops: {rinfo['fewest_hops']} (Cost: {rinfo['fewest_hops_cost']})")

    # Module C: Scheduling
    sc = res["scheduling_module"]
    print(f"[Module C: Rescue Scheduling] Total Windows: {sc['total_windows']}")
    print(f"  * Max Compatible Windows : {sc['max_count']} | Max Value Scheduled: {sc['max_value']}")

    # Module D: Dispatch
    dp = res["dispatch_module"]
    print(f"[Module D: Emergency Queue] Alarms: {dp['total_incidents']} | Max Queue Depth: {dp['max_queue_depth']} | Avg Latency: {dp['average_latency']} ticks")

    # Module E: Comms
    cm = res["comms_module"]
    huf = cm.get("huffman", {})
    pats_ok = all(p["matches"] for p in cm.get("patterns", []))
    reps_ok = all(r.get("within_bound", True) for r in cm.get("reports", []))
    print(f"[Module E: Radio Logs] Log Len: {cm['log_length']} | KMP Patterns Match: {pats_ok} | Edit Bound OK: {reps_ok}")
    print(f"  * Huffman Compression : {huf.get('huffman_bits', 0)} bits ({huf.get('avg_bits_per_symbol', 0)} bits/sym, {huf.get('compression_ratio_vs_ascii', 1.0)}x vs ASCII)")

    # Module F: Network MST
    nw = res["network_module"]
    print(f"[Module F: Network Planning] MST Cable Cost: {nw['total_cable_cost']} | Edges: {nw['edge_count']} | Connected Tree: {nw['is_spanning_tree']}")

    # Module G: Supply
    sp = res["supply_module"]
    print(f"[Module G: Chains & Cuts]")
    print(f"  * Drum Cutting (L={sp['drum_length']}) -> Optimal Revenue: {sp['drum_optimal_revenue']}")
    print(f"  * Matrix Chain (n={sp['pipeline_stages']}) -> Optimal Cost: {sp['pipeline_optimal_cost']} mults")

    # Module H: NP-Hard
    np_m = res["np_hard_module"]
    print(f"[Module H: Hard Planning]")
    print(f"  * Relief Tour Length : {np_m['tour_length']} ({np_m['tour_method']})")
    print(f"  * Vertex Cover Size  : {np_m['vertex_cover_size']} ({np_m['vertex_cover_method']})")
    print(f"  * 3-SAT Satisfied    : {np_m['sat_satisfied']} ({np_m['sat_method']}, {np_m['sat_clauses_satisfied']} clauses)")
    print(f"  * Subset Sum Rations : {np_m['rations_verified']} (Sum: {np_m['rations_sum']} == Target: {np_m['rations_target']})")

    # Module I: Nearest Sites & Checksums
    nc = res["nearest_checksums_module"]
    ce = nc["closest_pair_euclidean"]
    cs = nc["serial_checksum"]
    print(f"[Module I: Nearest Sites & Checksums]")
    print(f"  * Closest Sites (Eucl) : Pair {ce['pair']} at dist {ce['distance']}")
    print(f"  * Karatsuba Checksum   : {cs['left_digits']}d x {cs['right_digits']}d mod 1e9+7 = {cs['checksum_mod_10e9']}")

    # Claims
    if res.get("claims_verification"):
        print(f"[Tier S Verification Claims]")
        for k, v in res["claims_verification"].items():
            status = "VERIFIED (MATCH)" if v else ("MISMATCH" if v is False else "N/A")
            print(f"  * {k:22s}: {status}")
    print("=" * 74)


if __name__ == "__main__":
    main()
