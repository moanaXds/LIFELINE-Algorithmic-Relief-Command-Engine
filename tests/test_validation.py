"""
test_validation.py - Unit tests for the validation layer.
"""

import unittest
from src.validator import CaseValidator


class TestValidationLayer(unittest.TestCase):
    def setUp(self):
        self.valid_case = {
            "case_id": "TEST-01",
            "cases": {
                "case_id": "TEST-01",
                "tier": "S",
                "capacity": 50,
                "target_0": 1,
                "target_1": 2,
                "target_2": 3,
                "safety_vars": 5,
                "rations_target": 100
            },
            "crates": [
                {"crate_id": 1, "weight": 20, "value": 50},
                {"crate_id": 2, "weight": 40, "value": 80}
            ],
            "locations": [
                {"loc_id": 0, "type": "D", "penalty": 0},
                {"loc_id": 1, "type": "S", "penalty": 2},
                {"loc_id": 2, "type": "H", "penalty": 1},
                {"loc_id": 3, "type": "S", "penalty": 0}
            ],
            "roads": [
                {"road_no": 0, "u": 0, "v": 1, "minutes": 10, "cable": 5},
                {"road_no": 1, "u": 1, "v": 2, "minutes": 15, "cable": 8},
                {"road_no": 2, "u": 0, "v": 3, "minutes": 20, "cable": 12}
            ],
            "waves": [
                {"wave_no": 0, "road_no": 2}
            ],
            "windows": [
                {"window_id": 1, "start": 10, "finish": 50, "value": 20}
            ],
            "incidents": [
                {"alarm_id": 1, "tick": 0, "priority": 5},
                {"alarm_id": 2, "tick": 2, "priority": 8}
            ],
            "sites": [
                {"site_no": 0, "x": 10, "y": 20}
            ],
            "safety_rules": [
                {"rule_no": 1, "lit_1": 1, "lit_2": -2, "lit_3": 3}
            ],
            "rations": [
                {"item": 0, "value": 100, "planted": 1}
            ]
        }

    def test_valid_case_passes(self):
        ok, errors = CaseValidator.validate(self.valid_case)
        self.assertTrue(ok, f"Expected valid, got errors: {errors}")
        self.assertEqual(len(errors), 0)

    def test_capacity_exceeds_total_weight(self):
        case = dict(self.valid_case)
        case["cases"] = dict(self.valid_case["cases"])
        case["cases"]["capacity"] = 1000
        ok, errors = CaseValidator.validate(case)
        self.assertFalse(ok)
        self.assertTrue(any("exceeds total crate weight" in e for e in errors))

    def test_missing_hq(self):
        case = dict(self.valid_case)
        case["locations"] = [
            {"loc_id": 1, "type": "S", "penalty": 2}
        ]
        ok, errors = CaseValidator.validate(case)
        self.assertFalse(ok)
        self.assertTrue(any("HQ" in e for e in errors))

    def test_decreasing_alarm_ticks(self):
        case = dict(self.valid_case)
        case["incidents"] = [
            {"alarm_id": 1, "tick": 5, "priority": 5},
            {"alarm_id": 2, "tick": 3, "priority": 8}
        ]
        ok, errors = CaseValidator.validate(case)
        self.assertFalse(ok)
        self.assertTrue(any("decreasing" in e for e in errors))

    def test_invalid_target_type_or_hq(self):
        case = dict(self.valid_case)
        case["cases"] = dict(self.valid_case["cases"])
        case["cases"]["target_0"] = 0
        ok, errors = CaseValidator.validate(case)
        self.assertFalse(ok)
        self.assertTrue(any("Target location cannot be HQ" in e for e in errors))

    def test_duplicate_wave_road(self):
        case = dict(self.valid_case)
        case["waves"] = [
            {"wave_no": 0, "road_no": 2},
            {"wave_no": 1, "road_no": 2}
        ]
        ok, errors = CaseValidator.validate(case)
        self.assertFalse(ok)
        self.assertTrue(any("multiple waves" in e for e in errors))

    def test_repeated_switch_in_3sat_rule(self):
        case = dict(self.valid_case)
        case["safety_rules"] = [
            {"rule_no": 1, "lit_1": 1, "lit_2": -1, "lit_3": 3}
        ]
        ok, errors = CaseValidator.validate(case)
        self.assertFalse(ok)
        self.assertTrue(any("3 distinct switches" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
