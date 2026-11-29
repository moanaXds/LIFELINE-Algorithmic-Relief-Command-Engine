"""
validator.py - Comprehensive input validation layer for LIFELINE relief-command engine.

Checks:
- Schema presence and essential record integrity.
- Domain boundaries (capacities, positive weights/costs, non-negative coordinates).
- Graph validity (HQ existence, node boundaries, road endpoints, target nodes, waves).
- Cross-references across modules (sensor nodes, safety variables, rations).
"""

from typing import Dict, List, Any, Tuple


class ValidationError(Exception):
    """Raised when dataset fails domain constraints or schema checks."""
    pass


class CaseValidator:
    @staticmethod
    def validate(case_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validates case dataset against all operational and domain constraints.
        Returns (is_valid, list_of_errors).
        """
        errors: List[str] = []
        if not isinstance(case_data, dict):
            return False, ["Invalid case_data payload: expected dict"]

        case_id = case_data.get("case_id", "UNKNOWN")

        # 1. Cases Sheet
        case_meta = case_data.get("cases")
        if not case_meta or not isinstance(case_meta, dict):
            return False, [f"Missing 'cases' metadata entry for {case_id}"]

        tier = case_meta.get("tier")
        capacity = case_meta.get("capacity")
        if not isinstance(capacity, int) or capacity <= 0:
            errors.append(f"Capacity must be a positive integer, got {capacity}")
            capacity = 0

        # 2. Crates validation
        crates = case_data.get("crates", [])
        if not crates:
            errors.append("No crates provided")
        else:
            total_weight = 0
            seen_crate_ids = set()
            for c in crates:
                cid = c.get("crate_id")
                w = c.get("weight")
                v = c.get("value")
                if cid in seen_crate_ids:
                    errors.append(f"Duplicate crate_id {cid}")
                seen_crate_ids.add(cid)
                if not isinstance(w, int) or w <= 0:
                    errors.append(f"Crate {cid} has non-positive weight: {w}")
                else:
                    total_weight += w
                if not isinstance(v, int) or v < 0:
                    errors.append(f"Crate {cid} has negative value: {v}")
            if capacity > 0 and total_weight > 0 and capacity > total_weight:
                errors.append(f"Capacity {capacity} exceeds total crate weight {total_weight}")

        # 3. Locations, Roads, Targets, and Waves
        locations = case_data.get("locations", [])
        roads = case_data.get("roads", [])
        loc_map = {loc.get("loc_id"): loc for loc in locations}
        loc_ids = set(loc_map.keys())

        if 0 not in loc_ids:
            errors.append("HQ (location 0) missing from locations")
        elif loc_map[0].get("type") not in (None, "D"):
            errors.append(f"HQ (location 0) must be Depot 'D', got {loc_map[0].get('type')}")

        # Validate targets if present in metadata
        targets = [case_meta.get(f"target_{i}") for i in range(3) if case_meta.get(f"target_{i}") is not None]
        if targets:
            if len(set(targets)) != len(targets):
                errors.append(f"Duplicate target locations in metadata: {targets}")
            for t in targets:
                if t == 0:
                    errors.append("Target location cannot be HQ (0)")
                elif t not in loc_ids:
                    errors.append(f"Target location {t} missing from locations")
                elif loc_map[t].get("type") not in ("S", "H"):
                    errors.append(f"Target location {t} has type '{loc_map[t].get('type')}', expected 'S' or 'H'")

        road_ids = set()
        seen_pairs = set()
        for r in roads:
            rno = r.get("road_no")
            u, v = r.get("u"), r.get("v")
            road_ids.add(rno)
            if u not in loc_ids or v not in loc_ids:
                errors.append(f"Road {rno} references unknown endpoint: {u} or {v}")
            if u == v:
                errors.append(f"Road {rno} is a self-loop on location {u}")
            pair = (min(u, v), max(u, v)) if isinstance(u, int) and isinstance(v, int) else (u, v)
            if pair in seen_pairs:
                errors.append(f"Duplicate road edge {pair}")
            seen_pairs.add(pair)
            if not isinstance(r.get("minutes"), int) or r.get("minutes", 0) <= 0:
                errors.append(f"Road {rno} has non-positive travel minutes: {r.get('minutes')}")
            if "cable" in r and (not isinstance(r.get("cable"), int) or r.get("cable", 0) < 0):
                errors.append(f"Road {rno} has negative cable cost: {r.get('cable')}")

        # Closure waves validation
        waves = case_data.get("waves", [])
        closed_roads_seen = set()
        for w in waves:
            rno = w.get("road_no")
            if roads and rno not in road_ids:
                errors.append(f"Closure wave {w.get('wave_no')} references unknown road_no {rno}")
            if rno in closed_roads_seen:
                errors.append(f"Road {rno} closed in multiple waves")
            closed_roads_seen.add(rno)

        # 4. Windows validation
        windows = case_data.get("windows", [])
        for w in windows:
            s, f = w.get("start"), w.get("finish")
            val = w.get("value", 0)
            if not isinstance(s, int) or not isinstance(f, int) or s < 0 or f <= s:
                errors.append(f"Window {w.get('window_id')} invalid interval: [{s}, {f}]")
            if not isinstance(val, int) or val < 0:
                errors.append(f"Window {w.get('window_id')} negative value: {val}")

        # 5. Incidents validation
        incidents = case_data.get("incidents", [])
        last_tick = -1
        for inc in incidents:
            tick = inc.get("tick")
            prio = inc.get("priority", 1)
            if not isinstance(tick, int) or tick < 0:
                errors.append(f"Alarm {inc.get('alarm_id')} has invalid tick: {tick}")
                break
            if tick < last_tick:
                errors.append(f"Alarm ticks are decreasing: {tick} after {last_tick}")
                break
            if not isinstance(prio, int) or prio < 1:
                errors.append(f"Alarm {inc.get('alarm_id')} has invalid priority: {prio}")
            last_tick = tick

        # 6. Sites validation
        sites = case_data.get("sites", [])
        if not sites and tier != "X":
            errors.append("Sites table is empty")

        # 7. Pipeline dims validation
        pdims = case_data.get("pipeline_dims", [])
        for d in pdims:
            if not isinstance(d.get("dim"), int) or d.get("dim", 0) <= 0:
                errors.append(f"Pipeline dimension at index {d.get('idx')} is non-positive")

        # 8. Drum prices validation
        drum_prices = case_data.get("drum_prices", [])
        for dp in drum_prices:
            if not isinstance(dp.get("length"), int) or dp.get("length", 0) <= 0:
                errors.append(f"Drum length {dp.get('length')} must be positive")
            if not isinstance(dp.get("price"), int) or dp.get("price", 0) <= 0:
                errors.append(f"Drum piece of length {dp.get('length')} has non-positive price")

        # 9. Sensor edges validation
        sensor_nodes = case_meta.get("sensor_nodes", 0)
        for se in case_data.get("sensor_edges", []):
            u, v = se.get("u"), se.get("v")
            if u == v:
                errors.append(f"Sensor edge ({u}, {v}) is a self-loop")
            if sensor_nodes > 0 and (u < 0 or u >= sensor_nodes or v < 0 or v >= sensor_nodes):
                errors.append(f"Sensor edge ({u}, {v}) out of bounds [0, {sensor_nodes - 1}]")

        # 10. Safety rules & switches
        rules = case_data.get("safety_rules", [])
        safety_vars = case_meta.get("safety_vars", 0)
        for r in rules:
            lits = [r.get("lit_1"), r.get("lit_2"), r.get("lit_3")]
            if len({abs(x) for x in lits if isinstance(x, int)}) != 3:
                errors.append(f"Rule {r.get('rule_no')} does not contain 3 distinct switches: {lits}")
            for lit in lits:
                if not isinstance(lit, int) or abs(lit) == 0 or (safety_vars > 0 and abs(lit) > safety_vars):
                    errors.append(f"Rule {r.get('rule_no')} contains invalid switch literal: {lit}")

        # 11. Rations validation
        rations = case_data.get("rations", [])
        rations_target = case_meta.get("rations_target", 0)
        if rations and (not isinstance(rations_target, int) or rations_target < 0):
            errors.append(f"Rations target must be non-negative, got {rations_target}")

        return len(errors) == 0, errors
