"""
test_unit_algorithms.py - Comprehensive unit tests for all 9 decision modules (A through I).
"""

import random
import unittest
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
from src.algorithms.comms import (
    count_pattern_occurrences,
    levenshtein_distance,
    build_huffman_tree,
    huffman_encode,
    huffman_decode,
    analyze_huffman_compression
)
from src.algorithms.network import kruskal_mst, prim_mst
from src.algorithms.supply import solve_drum_cutting, solve_matrix_chain_multiplication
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
    closest_pair_bruteforce,
    karatsuba_multiply
)


class TestCargoAlgorithms(unittest.TestCase):
    def test_knapsack_small_optimal(self):
        capacity = 10
        crates = [
            {"crate_id": 1, "weight": 5, "value": 10},
            {"crate_id": 2, "weight": 4, "value": 40},
            {"crate_id": 3, "weight": 6, "value": 30},
            {"crate_id": 4, "weight": 3, "value": 50}
        ]
        val, selected = solve_01_knapsack(capacity, crates)
        self.assertEqual(val, 90)
        self.assertEqual(selected, [2, 4])

    def test_greedy_suboptimal_trap(self):
        capacity = 10
        crates = [
            {"crate_id": 1, "weight": 6, "value": 60},  # ratio 10.0
            {"crate_id": 2, "weight": 5, "value": 45},  # ratio 9.0
            {"crate_id": 3, "weight": 5, "value": 45}   # ratio 9.0
        ]
        opt_val, _ = solve_01_knapsack(capacity, crates)
        greedy_val, _ = solve_greedy_knapsack(capacity, crates)
        self.assertEqual(opt_val, 90)
        self.assertEqual(greedy_val, 60)
        self.assertGreater(opt_val, greedy_val)

    def test_greedy_exact_tie_breaking_by_crate_id(self):
        # Equal ratio (20/10 == 10/5 == 2.0): spec requires ascending crate_id tie-break!
        capacity = 10
        crates = [
            {"crate_id": 2, "weight": 10, "value": 20},
            {"crate_id": 1, "weight": 5, "value": 10},
        ]
        val, sel = solve_greedy_knapsack(capacity, crates)
        self.assertEqual(sel, [1])
        self.assertEqual(val, 10)


class TestRoutingAlgorithms(unittest.TestCase):
    def setUp(self):
        self.locations = [
            {"loc_id": 0, "type": "D", "penalty": 0},
            {"loc_id": 1, "type": "S", "penalty": 10},
            {"loc_id": 2, "type": "H", "penalty": 0}
        ]
        self.roads = [
            {"road_no": 0, "u": 0, "v": 2, "minutes": 50, "cable": 10},
            {"road_no": 1, "u": 0, "v": 1, "minutes": 10, "cable": 5},
            {"road_no": 2, "u": 1, "v": 2, "minutes": 10, "cable": 5}
        ]

    def test_cheapest_vs_fewest_hops_divergence(self):
        adj, penalties = build_graph(self.locations, self.roads)
        reachable = bfs_reachable_locations(0, adj, {0, 1, 2})
        self.assertEqual(reachable, [0, 1, 2])

        cheapest_cost, c_path = dijkstra_cheapest_path(0, 2, adj, penalties)
        hops, h_cost, h_path = fewest_hops_path(0, 2, adj, penalties)

        self.assertEqual(cheapest_cost, 30)
        self.assertEqual(c_path, [0, 1, 2])
        self.assertEqual(hops, 1)
        self.assertEqual(h_cost, 50)
        self.assertEqual(h_path, [0, 2])
        self.assertGreater(h_cost, cheapest_cost)

    def test_closure_waves(self):
        waves = [{"wave_no": 0, "road_no": 1}]
        reports = evaluate_closure_waves(self.locations, self.roads, waves, [2])
        self.assertEqual(len(reports), 1)
        self.assertTrue(reports[0]["targets_reachable"][2])


class TestSchedulingAndDispatch(unittest.TestCase):
    def test_interval_scheduling(self):
        windows = [
            {"window_id": 1, "start": 0, "finish": 10, "value": 50},
            {"window_id": 2, "start": 5, "finish": 15, "value": 100},
            {"window_id": 3, "start": 10, "finish": 20, "value": 50}
        ]
        cnt, sel_cnt = solve_interval_scheduling_count(windows)
        self.assertEqual(cnt, 2)
        self.assertEqual(sel_cnt, [1, 3])

        val, _ = solve_interval_scheduling_value(windows)
        self.assertEqual(val, 100)

    def test_alarm_dispatch_priority_and_sparse_ticks(self):
        incidents = [
            {"alarm_id": 1, "tick": 0, "priority": 2},
            {"alarm_id": 2, "tick": 0, "priority": 9},
            {"alarm_id": 3, "tick": 0, "priority": 5},
            {"alarm_id": 4, "tick": 1_000_000, "priority": 10}
        ]
        res = simulate_alarm_dispatch(incidents, service_rate_per_tick=1)
        self.assertEqual(res["dispatched_count"], 4)
        order = [d["alarm_id"] for d in res["dispatch_sequence"]]
        self.assertEqual(order, [2, 3, 1, 4])
        self.assertEqual(res["max_queue_depth"], 3)


class TestCommsNetworkAndSupply(unittest.TestCase):
    def test_levenshtein_distance(self):
        self.assertEqual(levenshtein_distance("KITTEN", "SITTING"), 3)
        self.assertEqual(levenshtein_distance("LIFELINE", "LIFELINE"), 0)
        self.assertEqual(levenshtein_distance("", "RELIEF"), 6)

    def test_kmp_pattern_occurrences_overlap_and_nearmiss(self):
        self.assertEqual(count_pattern_occurrences("AAAA", "AA"), 3)
        self.assertEqual(count_pattern_occurrences("AAAA", "B"), 0)
        # Trap 49 style near-miss pattern
        nearmiss = ("A" * 1000) + "B"
        self.assertEqual(count_pattern_occurrences(nearmiss, ("A" * 19) + "B"), 1)

    def test_huffman_coding_roundtrip(self):
        text = "OVERFOODROAD_CLOSEDNEEDWATERMEDSOS_AAAAABBBBBCCCC"
        root, codebook = build_huffman_tree(text)
        encoded = huffman_encode(text, codebook)
        decoded = huffman_decode(encoded, root)
        self.assertEqual(decoded, text)
        stats = analyze_huffman_compression(text)
        self.assertLess(stats["huffman_bits"], stats["original_bits_ascii"])

    def test_huffman_single_symbol(self):
        text = "AAAAAA"
        root, codebook = build_huffman_tree(text)
        self.assertEqual(codebook, {"A": "0"})
        encoded = huffman_encode(text, codebook)
        self.assertEqual(huffman_decode(encoded, root), text)

    def test_mst_kruskal_equals_prim(self):
        locations = [{"loc_id": i} for i in range(4)]
        roads = [
            {"road_no": 0, "u": 0, "v": 1, "cable": 10},
            {"road_no": 1, "u": 0, "v": 2, "cable": 6},
            {"road_no": 2, "u": 0, "v": 3, "cable": 5},
            {"road_no": 3, "u": 1, "v": 3, "cable": 15},
            {"road_no": 4, "u": 2, "v": 3, "cable": 4}
        ]
        kmst = kruskal_mst(locations, roads)
        pmst = prim_mst(locations, roads)
        self.assertTrue(kmst["is_spanning_tree"])
        self.assertEqual(kmst["total_cable_cost"], 19)  # 4 + 5 + 10
        self.assertEqual(kmst["total_cable_cost"], pmst["total_cable_cost"])

    def test_drum_cutting(self):
        prices = {1: 1, 2: 5, 3: 8, 4: 9, 5: 10}
        rev, cuts = solve_drum_cutting(4, prices)
        self.assertEqual(rev, 10)
        self.assertEqual(cuts, [2, 2])

    def test_matrix_chain(self):
        dims = [10, 30, 5, 60]
        cost, parens = solve_matrix_chain_multiplication(dims)
        self.assertEqual(cost, 4500)
        self.assertEqual(parens, "((A0 x A1) x A2)")


class TestNPHardAndGeometryMath(unittest.TestCase):
    def test_tsp_manhattan_exact(self):
        sites = [(0, 0), (0, 4), (4, 4), (4, 0)]
        cost, tour = held_karp_tsp(sites)
        self.assertEqual(cost, 16)
        self.assertEqual(len(tour), 4)

    def test_vertex_cover_exact_and_approx(self):
        edges = [(0, 1), (1, 2), (0, 2)]
        k, nodes = solve_min_vertex_cover_exact(3, edges)
        self.assertEqual(k, 2)
        self.assertEqual(len(nodes), 2)

        ak, anodes = solve_vertex_cover_approx(3, edges)
        aset = set(anodes)
        self.assertTrue(all(u in aset or v in aset for u, v in edges))
        self.assertGreaterEqual(ak, k)

    def test_3sat_solver_and_verifier(self):
        rules = [
            {"rule_no": 1, "lit_1": 1, "lit_2": -2, "lit_3": 3},
            {"rule_no": 2, "lit_1": -1, "lit_2": 2, "lit_3": 3}
        ]
        solved, assign, _ = solve_3sat(3, rules)
        self.assertTrue(solved)
        ok, satisfied, violated = verify_3sat_assignment(rules, assign)
        self.assertTrue(ok)
        self.assertEqual(satisfied, 2)
        self.assertEqual(violated, [])

    def test_subset_sum_solver(self):
        rations = [
            {"item": 0, "value": 15, "planted": 0},
            {"item": 1, "value": 22, "planted": 1},
            {"item": 2, "value": 9, "planted": 0},
            {"item": 3, "value": 14, "planted": 1},
        ]
        found, total, items = solve_subset_sum(rations, 36)
        self.assertTrue(found)
        self.assertEqual(total, 36)
        self.assertEqual(sum(rations[i]["value"] for i in items), 36)

    def test_closest_pair_matches_bruteforce(self):
        rng = random.Random(18)
        sites = [{"site_no": i, "x": rng.randint(0, 999), "y": rng.randint(0, 999)} for i in range(40)]
        dc_euc = closest_pair_of_points(sites, metric="euclidean")
        bf_euc = closest_pair_bruteforce(sites, metric="euclidean")
        self.assertEqual(dc_euc["distance"], bf_euc["distance"])

        dc_man = closest_pair_of_points(sites, metric="manhattan")
        bf_man = closest_pair_bruteforce(sites, metric="manhattan")
        self.assertEqual(dc_man["distance"], bf_man["distance"])

    def test_karatsuba_large_integer_multiplication(self):
        pairs = [
            (0, 123456789),
            (12345, 67890),
            (-9876543210123456789, 1234567890987654321),
            (int("9" * 64), int("8" * 64)),
            (123456789012345678901234567890, 98765432109876543210987654321)
        ]
        for a, b in pairs:
            self.assertEqual(karatsuba_multiply(a, b), a * b)


if __name__ == "__main__":
    unittest.main()
