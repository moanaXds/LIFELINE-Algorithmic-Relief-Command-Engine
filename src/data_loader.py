"""
data_loader.py - Reproducible streaming dataset loader for Phase 1 (.xlsx) and Phase 2 (CSV).

Supports:
1. Fast case-specific ingestion from master_release_v1 CSV tables (master data phase 2/).
2. Direct ingestion from Phase 1 OpenXML Excel workbooks (cases.xlsx) using pure Python
   standard library (zipfile + xml.etree.ElementTree), preserving zero external dependencies.
3. Single-pass group preloading and case-level caching.
"""

import os
import csv
import zipfile
import xml.etree.ElementTree as ET
from typing import Dict, List, Any, Optional
from src.config import DATA_DIR, TABLE_NAMES


class DataLoader:
    def __init__(self, data_dir: str = DATA_DIR, xlsx_path: Optional[str] = None):
        """
        Initializes DataLoader from either a CSV directory (default: master data phase 2/)
        or a Phase 1 Excel workbook (.xlsx) if xlsx_path is provided or data_dir ends with .xlsx.
        """
        if data_dir and data_dir.endswith(".xlsx"):
            xlsx_path = data_dir
            data_dir = os.path.dirname(os.path.abspath(xlsx_path))

        self.xlsx_path = xlsx_path
        self.data_dir = data_dir
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._all_cases_meta: Optional[List[Dict[str, Any]]] = None

        if self.xlsx_path:
            if not os.path.isfile(self.xlsx_path):
                raise FileNotFoundError(f"Workbook does not exist: {self.xlsx_path}")
            self._load_xlsx_into_cache()
        else:
            if not os.path.isdir(self.data_dir):
                raise FileNotFoundError(f"Data directory does not exist: {self.data_dir}")

    def _load_xlsx_into_cache(self) -> None:
        """Parses all 20 sheets from a Phase 1 .xlsx workbook using pure Python XML."""
        ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
        rel_ns = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"

        with zipfile.ZipFile(self.xlsx_path, "r") as zf:
            # Optional sharedStrings support if Excel re-saved the file
            shared_strings: List[str] = []
            if "xl/sharedStrings.xml" in zf.namelist():
                ss_root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
                for si in ss_root.findall("m:si", ns):
                    parts = [t.text or "" for t in si.findall(".//m:t", ns)]
                    shared_strings.append("".join(parts))

            # Map rId -> Target worksheet path
            rels_root = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
            rid_to_target: Dict[str, str] = {}
            for rel in rels_root:
                rid = rel.attrib.get("Id")
                target = rel.attrib.get("Target", "")
                if target.startswith("/"):
                    target = target.lstrip("/")
                elif not target.startswith("xl/"):
                    target = f"xl/{target}"
                if rid:
                    rid_to_target[rid] = target

            wb_root = ET.fromstring(zf.read("xl/workbook.xml"))
            sheet_targets: Dict[str, str] = {}
            for sheet_el in wb_root.findall(".//m:sheet", ns):
                name = sheet_el.attrib.get("name", "")
                rid = sheet_el.attrib.get(rel_ns, "")
                if name and rid in rid_to_target:
                    sheet_targets[name] = rid_to_target[rid]

            loaded: Dict[str, Dict[str, Any]] = {}

            for tbl in TABLE_NAMES:
                target_path = sheet_targets.get(tbl)
                if not target_path or target_path not in zf.namelist():
                    continue

                sheet_root = ET.fromstring(zf.read(target_path))
                headers: Optional[List[str]] = None

                for row_el in sheet_root.findall(".//m:row", ns):
                    row_vals = self._parse_xlsx_row(row_el, ns, shared_strings)
                    if not row_vals:
                        continue
                    if headers is None:
                        headers = [str(h) for h in row_vals]
                        continue

                    # Pad if trailing cells omitted
                    while len(row_vals) < len(headers):
                        row_vals.append("")
                    row_dict = dict(zip(headers, row_vals))
                    cid = str(row_dict.get("case_id", ""))
                    if not cid:
                        continue

                    if cid not in loaded:
                        loaded[cid] = {"case_id": cid}
                    if tbl not in loaded[cid]:
                        loaded[cid][tbl] = []

                    loaded[cid][tbl].append(self._cast_row_types(tbl, row_dict))

            meta_list: List[Dict[str, Any]] = []
            for cid, cdata in loaded.items():
                for tbl in TABLE_NAMES:
                    if tbl not in cdata:
                        cdata[tbl] = []
                if cdata["cases"]:
                    cdata["cases"] = cdata["cases"][0]
                    meta_list.append(cdata["cases"])
                else:
                    cdata["cases"] = None
                if cdata["claims"]:
                    cdata["claims"] = cdata["claims"][0]
                else:
                    cdata["claims"] = None
                self._cache[cid] = cdata

            self._all_cases_meta = meta_list

    @staticmethod
    def _col_letter_to_idx(ref: str) -> int:
        idx = 0
        for ch in ref:
            if ch.isalpha():
                idx = idx * 26 + (ord(ch.upper()) - ord("A") + 1)
            else:
                break
        return max(0, idx - 1)

    def _parse_xlsx_row(self, row_el: ET.Element, ns: Dict[str, str], shared_strings: List[str]) -> List[str]:
        cells = row_el.findall("m:c", ns)
        if not cells:
            return []
        values: List[str] = []
        for c in cells:
            ref = c.attrib.get("r", "")
            col_idx = self._col_letter_to_idx(ref) if ref else len(values)
            while len(values) < col_idx:
                values.append("")

            ctype = c.attrib.get("t", "")
            if ctype == "inlineStr":
                is_el = c.find("m:is", ns)
                text = "".join(t.text or "" for t in is_el.findall(".//m:t", ns)) if is_el is not None else ""
                values.append(text)
            elif ctype == "s":
                v_el = c.find("m:v", ns)
                idx = int(v_el.text) if v_el is not None and v_el.text else 0
                values.append(shared_strings[idx] if 0 <= idx < len(shared_strings) else "")
            elif ctype == "str":
                v_el = c.find("m:v", ns)
                values.append(v_el.text if v_el is not None and v_el.text is not None else "")
            else:
                v_el = c.find("m:v", ns)
                values.append(v_el.text if v_el is not None and v_el.text is not None else "")
        return values

    def preload_group_cases(self, group_prefix: str = "18-") -> Dict[str, Dict[str, Any]]:
        """
        Single-pass preloader for all cases matching a prefix (e.g. '18-').
        Works for both cached .xlsx workbooks and CSV directories.
        """
        if self.xlsx_path:
            return {cid: data for cid, data in self._cache.items() if cid.startswith(group_prefix)}

        loaded: Dict[str, Dict[str, Any]] = {}
        target_bytes = group_prefix.encode("utf-8")

        for tbl in TABLE_NAMES:
            file_path = os.path.join(self.data_dir, f"{tbl}.csv")
            if not os.path.isfile(file_path):
                continue

            with open(file_path, "rb") as f:
                header_line = f.readline().decode("utf-8").strip()
                headers = header_line.split(",")

                for line in f:
                    if line.startswith(target_bytes):
                        decoded = line.decode("utf-8").rstrip("\r\n")
                        parts = decoded.split(",")
                        if len(parts) > len(headers):
                            parsed = next(csv.reader([decoded]))
                            row_dict = dict(zip(headers, parsed))
                        else:
                            row_dict = dict(zip(headers, parts))

                        cid = row_dict["case_id"]
                        if cid not in loaded:
                            loaded[cid] = {"case_id": cid}
                        if tbl not in loaded[cid]:
                            loaded[cid][tbl] = []

                        typed_row = self._cast_row_types(tbl, row_dict)
                        loaded[cid][tbl].append(typed_row)

        # Post-process cases and claims to single objects and ensure all tables exist
        for cid, cdata in loaded.items():
            for tbl in TABLE_NAMES:
                if tbl not in cdata:
                    cdata[tbl] = []
            if cdata["cases"]:
                cdata["cases"] = cdata["cases"][0]
            else:
                cdata["cases"] = None
            if cdata["claims"]:
                cdata["claims"] = cdata["claims"][0]
            else:
                cdata["claims"] = None
            self._cache[cid] = cdata

        return loaded

    def list_cases(self) -> List[Dict[str, Any]]:
        """Reads all case definitions from cases.csv or cached .xlsx workbook."""
        if self._all_cases_meta is not None:
            return list(self._all_cases_meta)

        cases_file = os.path.join(self.data_dir, "cases.csv")
        if not os.path.isfile(cases_file):
            raise FileNotFoundError(f"Cases metadata file missing: {cases_file}")

        cases = []
        with open(cases_file, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                typed_row = self._cast_row_types("cases", row)
                cases.append(typed_row)
        self._all_cases_meta = cases
        return list(cases)

    def get_case_metadata(self, case_id: str) -> Optional[Dict[str, Any]]:
        """Retrieves metadata row for a specific case_id."""
        if case_id in self._cache and self._cache[case_id].get("cases"):
            return self._cache[case_id]["cases"]
        for c in self.list_cases():
            if c["case_id"] == case_id:
                return c
        return None

    def load_case(self, case_id: str) -> Dict[str, Any]:
        """
        Loads all 20 tables for a given case_id using fast line scanning or memory cache.
        Returns a dictionary with table names mapped to structured row objects.
        """
        if case_id in self._cache:
            return self._cache[case_id]

        if self.xlsx_path:
            # Case not present in the loaded workbook
            empty = {"case_id": case_id}
            for tbl in TABLE_NAMES:
                empty[tbl] = None if tbl in ("cases", "claims") else []
            return empty

        case_data: Dict[str, Any] = {"case_id": case_id}
        target_prefix = f"{case_id},".encode("utf-8")

        for tbl in TABLE_NAMES:
            file_path = os.path.join(self.data_dir, f"{tbl}.csv")
            if not os.path.isfile(file_path):
                case_data[tbl] = None if tbl in ("cases", "claims") else []
                continue

            with open(file_path, "rb") as f:
                header_line = f.readline().decode("utf-8").strip()
                headers = header_line.split(",")

                rows = []
                for line in f:
                    if line.startswith(target_prefix):
                        decoded = line.decode("utf-8").rstrip("\r\n")
                        parts = decoded.split(",")
                        if len(parts) > len(headers):
                            parsed = next(csv.reader([decoded]))
                            row_dict = dict(zip(headers, parsed))
                        else:
                            row_dict = dict(zip(headers, parts))
                        rows.append(self._cast_row_types(tbl, row_dict))

                if tbl in ("cases", "claims"):
                    case_data[tbl] = rows[0] if rows else None
                else:
                    case_data[tbl] = rows

        return case_data

    @staticmethod
    def _cast_row_types(table: str, row: Dict[str, Any]) -> Dict[str, Any]:
        """Casts string values to appropriate types based on table schema."""
        out = dict(row)
        int_cols_map = {
            "cases": ["group_seed", "case_no", "scenario", "capacity", "target_0", "target_1", "target_2",
                      "edit_bound", "tour_length", "sensor_nodes", "sensor_k", "safety_vars", "rations_target"],
            "crates": ["crate_id", "cat", "weight", "value", "expiry", "serial"],
            "locations": ["loc_id", "penalty"],
            "roads": ["road_no", "u", "v", "minutes", "cable"],
            "waves": ["wave_no", "road_no"],
            "radio_log": ["part"],
            "radio_patterns": ["pattern_no", "count"],
            "windows": ["window_id", "start", "finish", "value"],
            "incidents": ["alarm_id", "tick", "priority"],
            "sites": ["site_no", "x", "y"],
            "tour": ["step", "site_no"],
            "pipeline_dims": ["idx", "dim"],
            "drum_prices": ["length", "price"],
            "sensor_edges": ["u", "v"],
            "sensor_cover": ["node"],
            "safety_rules": ["rule_no", "lit_1", "lit_2", "lit_3"],
            "safety_planted": ["switch", "value"],
            "rations": ["item", "value", "planted"],
            "claims": ["cargo_opt", "window_count_opt", "window_value_opt", "drum_opt", "tour_opt", "cover_min"],
        }
        for k in int_cols_map.get(table, []):
            if k in out and out[k] != "" and out[k] is not None:
                out[k] = int(out[k])
        return out
