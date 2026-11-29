"""
test_integration.py - End-to-end integration tests for CampaignCoordinator across both
Phase 2 master_release_v1 CSVs and Phase 1 cases.xlsx workbook.
"""

import unittest
from src.engine import CampaignCoordinator
from src.data_loader import DataLoader


class TestIntegrationPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.csv_loader = DataLoader()
        cls.csv_loader.preload_group_cases("18-")
        cls.csv_coord = CampaignCoordinator(data_loader=cls.csv_loader)

        cls.xlsx_loader = DataLoader(xlsx_path="cases.xlsx")
        cls.xlsx_coord = CampaignCoordinator(data_loader=cls.xlsx_loader)

    def _assert_all_9_modules(self, res: dict):
        expected_keys = [
            "cargo_module",
            "routing_module",
            "scheduling_module",
            "dispatch_module",
            "comms_module",
            "network_module",
            "supply_module",
            "np_hard_module",
            "nearest_checksums_module",
        ]
        for k in expected_keys:
            self.assertIn(k, res, f"Missing module key: {k}")

        self.assertGreater(res["cargo_module"]["optimal_value"], 0)
        self.assertEqual(len(res["routing_module"]["targets"]), 3)
        self.assertGreater(res["routing_module"]["reachable_locations_count"], 0)
        self.assertGreater(res["scheduling_module"]["max_count"], 0)
        self.assertIn("huffman", res["comms_module"])
        self.assertTrue(res["network_module"]["is_spanning_tree"])
        self.assertGreater(res["supply_module"]["drum_optimal_revenue"], 0)
        self.assertTrue(res["np_hard_module"]["sat_satisfied"])
        self.assertTrue(res["np_hard_module"]["rations_verified"])
        self.assertIsNotNone(res["nearest_checksums_module"]["closest_pair_euclidean"]["pair"])

    def test_e2e_csv_tier_s_and_m(self):
        for cid, tier in [("18-00", "S"), ("18-20", "M")]:
            res = self.csv_coord.run_case(cid)
            self.assertEqual(res["status"], "SUCCESS")
            self.assertEqual(res["tier"], tier)
            self._assert_all_9_modules(res)

    def test_e2e_csv_tier_l_and_all_traps_x(self):
        for cid in ["18-44", "18-46", "18-47", "18-48", "18-49"]:
            res = self.csv_coord.run_case(cid)
            self.assertEqual(res["status"], "SUCCESS", f"Case {cid} failed!")
            self._assert_all_9_modules(res)

    def test_e2e_phase1_xlsx_compatibility(self):
        for cid in ["18-00", "18-20", "18-47", "18-49"]:
            res = self.xlsx_coord.run_case(cid)
            self.assertEqual(res["status"], "SUCCESS", f"Phase 1 cases.xlsx {cid} failed!")
            self._assert_all_9_modules(res)


if __name__ == "__main__":
    unittest.main()
