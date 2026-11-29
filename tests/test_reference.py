"""
test_reference.py - Reference tests verifying exact match against Tier S claims and
independent brute-force baselines across Phase 1 (cases.xlsx) and Phase 2 (CSVs).
"""

import unittest
from src.engine import CampaignCoordinator
from src.data_loader import DataLoader
from src.algorithms.network import prim_mst
from src.algorithms.geometry_math import closest_pair_bruteforce, karatsuba_multiply


class TestReferenceClaims(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.csv_loader = DataLoader()
        cls.csv_loader.preload_group_cases("18-")
        cls.csv_coord = CampaignCoordinator(data_loader=cls.csv_loader)

        cls.xlsx_loader = DataLoader(xlsx_path="cases.xlsx")
        cls.xlsx_coord = CampaignCoordinator(data_loader=cls.xlsx_loader)

    def _verify_all_tier_s(self, coord: CampaignCoordinator, loader: DataLoader, label: str):
        for c_idx in range(20):
            case_id = f"18-{c_idx:02d}"
            res = coord.run_case(case_id)
            self.assertEqual(res["status"], "SUCCESS", f"{label} {case_id} failed")
            claims_ver = res.get("claims_verification")
            self.assertIsNotNone(claims_ver, f"Claims missing for Tier S {label} {case_id}")

            self.assertTrue(claims_ver["cargo_matches"], f"Cargo mismatch in {label} {case_id}")
            self.assertTrue(claims_ver["window_count_matches"], f"Window count mismatch in {label} {case_id}")
            self.assertTrue(claims_ver["window_value_matches"], f"Window value mismatch in {label} {case_id}")
            self.assertTrue(claims_ver["drum_matches"], f"Drum mismatch in {label} {case_id}")
            if claims_ver["tour_matches"] is not None:
                self.assertTrue(claims_ver["tour_matches"], f"Tour mismatch in {label} {case_id}")
            if claims_ver["cover_matches"] is not None:
                self.assertTrue(claims_ver["cover_matches"], f"Cover mismatch in {label} {case_id}")

            # Independent reference checks for Modules F and I
            cdata = loader.load_case(case_id)
            pmst = prim_mst(cdata["locations"], cdata["roads"])
            self.assertEqual(
                res["network_module"]["total_cable_cost"],
                pmst["total_cable_cost"],
                f"Kruskal vs Prim MST mismatch in {label} {case_id}"
            )
            bf_cp = closest_pair_bruteforce(cdata["sites"], metric="euclidean")
            self.assertEqual(
                res["nearest_checksums_module"]["closest_pair_euclidean"]["distance"],
                bf_cp["distance"],
                f"Closest pair mismatch in {label} {case_id}"
            )

    def test_tier_s_reference_claims_master_csv(self):
        self._verify_all_tier_s(self.csv_coord, self.csv_loader, "master_csv")

    def test_tier_s_reference_claims_phase1_xlsx(self):
        self._verify_all_tier_s(self.xlsx_coord, self.xlsx_loader, "cases.xlsx")

    def test_karatsuba_reference_identities(self):
        self.assertEqual(karatsuba_multiply(99999999, 88888888), 99999999 * 88888888)


if __name__ == "__main__":
    unittest.main()
