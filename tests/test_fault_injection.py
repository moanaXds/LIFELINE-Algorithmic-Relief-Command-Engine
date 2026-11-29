"""
test_fault_injection.py - Robustness tests against corrupted inputs and extreme edge cases.
"""

import unittest
from src.validator import CaseValidator
from src.engine import CampaignCoordinator
from src.data_loader import DataLoader
from src.algorithms.cargo import solve_01_knapsack, solve_greedy_knapsack
from src.algorithms.routing import dijkstra_cheapest_path, fewest_hops_path, build_graph, evaluate_closure_waves
from src.algorithms.scheduling import solve_interval_scheduling_count, solve_interval_scheduling_value
from src.algorithms.dispatch import simulate_alarm_dispatch
from src.algorithms.comms import analyze_huffman_compression, count_pattern_occurrences
from src.algorithms.network import kruskal_mst
from src.algorithms.supply import solve_drum_cutting, solve_matrix_chain_multiplication
from src.algorithms.np_hard import held_karp_tsp, nearest_neighbor_tsp, solve_subset_sum
from src.algorithms.geometry_math import closest_pair_of_points, karatsuba_multiply


class TestFaultInjection(unittest.TestCase):
    def test_corrupted_crate_negative_weight(self):
        case = {
            "case_id": "FAULT-01",
            "cases": {"case_id": "FAULT-01", "tier": "S", "capacity": 10},
            "crates": [{"crate_id": 1, "weight": -5, "value": 100}]
        }
        ok, errors = CaseValidator.validate(case)
        self.assertFalse(ok)
        self.assertTrue(any("non-positive weight" in e for e in errors))

    def test_missing_case_id_handled_cleanly(self):
        loader = DataLoader(xlsx_path="cases.xlsx")
        coord = CampaignCoordinator(loader)
        res = coord.run_case("99-99")
        self.assertEqual(res["status"], "VALIDATION_FAILED")

    def test_empty_inputs_graceful_handling(self):
        self.assertEqual(solve_01_knapsack(0, []), (0, []))
        self.assertEqual(solve_greedy_knapsack(10, [{"crate_id": 1, "weight": 0, "value": 50}]), (0, []))
        self.assertEqual(solve_interval_scheduling_count([]), (0, []))
        self.assertEqual(solve_interval_scheduling_value([]), (0, []))
        self.assertEqual(simulate_alarm_dispatch([])["total_alarms"], 0)
        self.assertEqual(analyze_huffman_compression("")["huffman_bits"], 0)
        self.assertEqual(count_pattern_occurrences("", "AA"), 0)
        self.assertEqual(kruskal_mst([], [])["edge_count"], 0)
        self.assertEqual(solve_drum_cutting(0, {}), (0, []))
        self.assertEqual(solve_matrix_chain_multiplication([]), (0, ""))
        self.assertEqual(held_karp_tsp([]), (0, []))
        self.assertEqual(nearest_neighbor_tsp([]), (0, []))
        self.assertEqual(solve_subset_sum([], 10), (False, 0, []))
        self.assertEqual(closest_pair_of_points([])["pair"], None)
        self.assertEqual(karatsuba_multiply(0, 9999999999), 0)

    def test_invalid_dispatch_service_rate_raises(self):
        with self.assertRaises(ValueError):
            simulate_alarm_dispatch([{"alarm_id": 1, "tick": 0, "priority": 5}], service_rate_per_tick=0)

    def test_disconnected_target_and_mst(self):
        locations = [
            {"loc_id": 0, "type": "D", "penalty": 0},
            {"loc_id": 1, "type": "S", "penalty": 0}
        ]
        adj, penalties = build_graph(locations, [])
        self.assertEqual(dijkstra_cheapest_path(0, 1, adj, penalties), (float("inf"), []))
        self.assertEqual(fewest_hops_path(0, 1, adj, penalties), (float("inf"), float("inf"), []))
        mst = kruskal_mst(locations, [])
        self.assertFalse(mst["is_spanning_tree"])
        self.assertEqual(evaluate_closure_waves([], [], [], [1]), [])


if __name__ == "__main__":
    unittest.main()
