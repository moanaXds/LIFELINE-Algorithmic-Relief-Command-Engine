"""
engine.py - Campaign Coordinator for the LIFELINE Relief-Command Engine.

Orchestrates the entire relief pipeline across all 9 modules (A through I):
1. Data ingestion via DataLoader (CSV master_release_v1 or Phase 1 .xlsx).
2. Domain and schema validation via CaseValidator.
3. Decision module execution:
   - Module A: Cargo 0/1 knapsack (O(C)-space DP) & greedy baseline.
   - Module B: Dijkstra cheapest paths, BFS reachable locations, fewest-road paths, closure waves.
   - Module C: Interval scheduling for rescue windows (count & weighted DP).
   - Module D: Incident dispatch priority queue simulation.
   - Module E: Radio intelligence (KMP pattern matching, Levenshtein DP, Huffman coding).
   - Module F: Network planning (Kruskal & Prim Minimum Spanning Tree over cable cost).
   - Module G: Chains and cuts (Matrix-chain multiplication & rod/drum cutting DP).
   - Module H: Hard planning (TSP, Vertex Cover exact/approx, 3-SAT solver, Subset Sum solver).
   - Module I: Nearest sites (Closest Pair D&C) & checksums (Karatsuba large int multiply).
4. Structured command report and Tier S claim verification.
"""

import time
from typing import Dict, Any, Optional

from src.data_loader import DataLoader
from src.validator import CaseValidator
from src.algorithms.cargo import solve_01_knapsack, solve_greedy_knapsack
from src.algorithms.routing import (
    build_graph,
    bfs_reachable_locations,
    dijkstra_cheapest_path,
    fewest_hops_path,
    evaluate_closure_waves
)
from src.algorithms.scheduling import (
    solve_interval_scheduling_count,
    solve_interval_scheduling_value
)
from src.algorithms.dispatch import simulate_alarm_dispatch
from src.algorithms.comms import analyze_radio_intelligence
from src.algorithms.network import kruskal_mst
from src.algorithms.supply import (
    solve_drum_cutting,
    solve_matrix_chain_multiplication
)
from src.algorithms.np_hard import (
    held_karp_tsp,
    nearest_neighbor_tsp,
    solve_min_vertex_cover_exact,
    solve_vertex_cover_approx,
    solve_3sat,
    verify_3sat_assignment,
    solve_subset_sum,
    verify_rations_subset
)
from src.algorithms.geometry_math import (
    closest_pair_of_points,
    compute_serial_checksum_product
)
from src.config import SCENARIO_NAMES


class CampaignCoordinator:
    def __init__(self, data_loader: Optional[DataLoader] = None):
        self.loader = data_loader or DataLoader()

    def run_case(self, case_id: str, skip_validation: bool = False) -> Dict[str, Any]:
        """
        Executes end-to-end command engine pipeline for a given case.
        Returns a comprehensive report containing all 9 module outputs and execution metrics.
        """
        start_time = time.perf_counter()

        # Step 1: Ingestion
        load_start = time.perf_counter()
        case_data = self.loader.load_case(case_id)
        load_time = time.perf_counter() - load_start

        # Step 2: Validation
        val_start = time.perf_counter()
        if not skip_validation:
            is_valid, errors = CaseValidator.validate(case_data)
            if not is_valid:
                return {
                    "case_id": case_id,
                    "status": "VALIDATION_FAILED",
                    "errors": errors,
                    "execution_time_sec": time.perf_counter() - start_time
                }
        val_time = time.perf_counter() - val_start

        meta = case_data.get("cases", {})
        tier = meta.get("tier", "UNKNOWN")
        scenario_id = meta.get("scenario", 1)
        scenario_name = SCENARIO_NAMES.get(scenario_id, "Unknown Scenario")

        # --- Module A: Relief Inventory (0/1 Knapsack) ---
        capacity = meta.get("capacity", 0)
        crates = case_data.get("crates", [])
        cargo_opt, cargo_selected = solve_01_knapsack(capacity, crates)
        cargo_greedy, _ = solve_greedy_knapsack(capacity, crates)

        # --- Module B: Route Planning ---
        locations = case_data.get("locations", [])
        roads = case_data.get("roads", [])
        waves = case_data.get("waves", [])
        targets = [meta.get(f"target_{i}") for i in range(3) if meta.get(f"target_{i}") is not None]

        adj, penalties = build_graph(locations, roads)
        valid_node_ids = {loc["loc_id"] for loc in locations}
        reachable_locs = bfs_reachable_locations(0, adj, valid_nodes=valid_node_ids)

        routes = {}
        for tgt in targets:
            cheapest_cost, c_path = dijkstra_cheapest_path(0, tgt, adj, penalties)
            hops, h_cost, h_path = fewest_hops_path(0, tgt, adj, penalties)
            routes[tgt] = {
                "cheapest_cost": cheapest_cost,
                "cheapest_path": c_path,
                "fewest_hops": hops,
                "fewest_hops_cost": h_cost,
                "fewest_hops_path": h_path,
                "divergence": h_cost > cheapest_cost
            }

        wave_simulation = evaluate_closure_waves(locations, roads, waves, targets)

        # --- Module C: Rescue Scheduling ---
        windows = case_data.get("windows", [])
        win_count_opt, win_count_sel = solve_interval_scheduling_count(windows)
        win_val_opt, win_val_sel = solve_interval_scheduling_value(windows)

        # --- Module D: Emergency Queue ---
        incidents = case_data.get("incidents", [])
        dispatch_report = simulate_alarm_dispatch(incidents)

        # --- Module E: Radio Logs (KMP, Edit Distance, Huffman) ---
        log_parts = case_data.get("radio_log", [])
        patterns = case_data.get("radio_patterns", [])
        reports = case_data.get("radio_reports", [])
        edit_bound = meta.get("edit_bound")
        comms_report = analyze_radio_intelligence(log_parts, patterns, reports, edit_bound=edit_bound)

        # --- Module F: Network Planning (Minimum Spanning Tree) ---
        mst_report = kruskal_mst(locations, roads)

        # --- Module G: Chains and Cuts (Drum Cutting & Matrix Chain) ---
        drum_prices = {dp["length"]: dp["price"] for dp in case_data.get("drum_prices", [])}
        drum_len = max(drum_prices.keys()) if drum_prices else 0
        drum_opt, drum_cuts = solve_drum_cutting(drum_len, drum_prices)

        pdims = [p["dim"] for p in sorted(case_data.get("pipeline_dims", []), key=lambda p: p["idx"])]
        if pdims:
            pipeline_opt_mults, pipeline_parens = solve_matrix_chain_multiplication(pdims)
        else:
            pipeline_opt_mults, pipeline_parens = 0, ""

        # --- Module H: Hard Planning (TSP, Vertex Cover, 3-SAT, Subset Sum) ---
        sites_data = case_data.get("sites", [])
        sorted_sites = sorted(sites_data, key=lambda s: s["site_no"])
        sites_coords = [(s["x"], s["y"]) for s in sorted_sites]

        if len(sites_coords) <= 12:
            tsp_len, tsp_tour = held_karp_tsp(sites_coords)
            tsp_method = "Held-Karp Exact DP"
        else:
            tsp_len, tsp_tour = nearest_neighbor_tsp(sites_coords)
            tsp_method = "Nearest-Neighbor Heuristic"

        sensor_edges = [(e["u"], e["v"]) for e in case_data.get("sensor_edges", [])]
        num_sensors = meta.get("sensor_nodes", 0)
        if num_sensors <= 14 and len(sensor_edges) <= 40:
            cover_size, cover_nodes = solve_min_vertex_cover_exact(num_sensors, sensor_edges)
            cover_method = "Exact Exhaustive"
        else:
            cover_size, cover_nodes = solve_vertex_cover_approx(num_sensors, sensor_edges)
            cover_method = "Greedy Max-Degree Approx"

        # 3-SAT: run actual solver + verify against planted switches if present
        safety_rules = case_data.get("safety_rules", [])
        safety_vars = meta.get("safety_vars", 0)
        sat_solved, sat_assignment, sat_method = solve_3sat(safety_vars, safety_rules)
        sat_ok, sat_satisfied, _ = verify_3sat_assignment(safety_rules, sat_assignment)

        safety_planted = {sp["switch"]: sp["value"] for sp in case_data.get("safety_planted", [])}
        planted_sat_ok = None
        if safety_planted:
            planted_sat_ok, _, _ = verify_3sat_assignment(safety_rules, safety_planted)

        # Subset Sum (Rations): solve from scratch + verify against target
        rations = case_data.get("rations", [])
        rations_target = meta.get("rations_target", 0)
        rations_found, rations_solved_sum, rations_selected = solve_subset_sum(rations, rations_target)
        _, rations_planted_sum, _ = verify_rations_subset(rations, rations_target)

        # --- Module I: Nearest Sites and Checksums (Closest Pair & Karatsuba) ---
        closest_euc = closest_pair_of_points(sorted_sites, metric="euclidean")
        closest_man = closest_pair_of_points(sorted_sites, metric="manhattan")
        checksum_info = compute_serial_checksum_product(crates)

        total_exec_time = time.perf_counter() - start_time

        # Match against authoritative Tier S claims if present
        claims = case_data.get("claims")
        claims_verification = None
        if claims:
            claims_verification = {
                "cargo_matches": cargo_opt == claims.get("cargo_opt"),
                "window_count_matches": win_count_opt == claims.get("window_count_opt"),
                "window_value_matches": win_val_opt == claims.get("window_value_opt"),
                "drum_matches": drum_opt == claims.get("drum_opt"),
                "tour_matches": tsp_len == claims.get("tour_opt") if len(sites_coords) <= 12 else None,
                "cover_matches": cover_size == claims.get("cover_min") if num_sensors <= 14 else None,
            }

        return {
            "case_id": case_id,
            "status": "SUCCESS",
            "tier": tier,
            "scenario": {
                "id": scenario_id,
                "name": scenario_name
            },
            "timings_ms": {
                "load": round(load_time * 1000, 2),
                "validation": round(val_time * 1000, 2),
                "execution": round((total_exec_time - load_time - val_time) * 1000, 2),
                "total": round(total_exec_time * 1000, 2)
            },
            "cargo_module": {
                "capacity": capacity,
                "num_crates": len(crates),
                "optimal_value": cargo_opt,
                "greedy_value": cargo_greedy,
                "greedy_gap": cargo_opt - cargo_greedy,
                "selected_crates": cargo_selected
            },
            "routing_module": {
                "total_locations": len(locations),
                "reachable_locations_count": len(reachable_locs),
                "all_locations_reachable": len(reachable_locs) == len(locations),
                "targets": targets,
                "routes": routes,
                "closure_waves": wave_simulation
            },
            "scheduling_module": {
                "total_windows": len(windows),
                "max_count": win_count_opt,
                "max_value": win_val_opt,
                "selected_count_ids": win_count_sel,
                "selected_value_ids": win_val_sel
            },
            "dispatch_module": {
                "total_incidents": dispatch_report["total_alarms"],
                "dispatched_count": dispatch_report["dispatched_count"],
                "max_queue_depth": dispatch_report["max_queue_depth"],
                "average_latency": dispatch_report["average_latency"]
            },
            "comms_module": comms_report,
            "network_module": mst_report,
            "supply_module": {
                "drum_length": drum_len,
                "drum_optimal_revenue": drum_opt,
                "drum_cuts": drum_cuts,
                "pipeline_stages": len(pdims) - 1 if pdims else 0,
                "pipeline_optimal_cost": pipeline_opt_mults,
                "pipeline_parens": pipeline_parens
            },
            "np_hard_module": {
                "tour_length": tsp_len,
                "tour_method": tsp_method,
                "tour_order": tsp_tour,
                "vertex_cover_size": cover_size,
                "vertex_cover_method": cover_method,
                "sat_satisfied": sat_ok,
                "sat_method": sat_method,
                "sat_clauses_satisfied": sat_satisfied,
                "planted_sat_verified": planted_sat_ok,
                "rations_verified": rations_found and rations_solved_sum == rations_target,
                "rations_sum": rations_solved_sum,
                "rations_planted_sum": rations_planted_sum,
                "rations_target": rations_target,
                "rations_selected_count": len(rations_selected)
            },
            "nearest_checksums_module": {
                "closest_pair_euclidean": closest_euc,
                "closest_pair_manhattan": closest_man,
                "serial_checksum": checksum_info
            },
            "claims_verification": claims_verification
        }
