"""
config.py - Global configurations and constants for the LIFELINE Relief-Command Engine.
"""

import os

# Default directories
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "master data phase 2")
RESULTS_DIR = os.path.join(BASE_DIR, "results")

# Ensure results directory exists
os.makedirs(RESULTS_DIR, exist_ok=True)

# Problem alphabet
ALPHABET_38 = [chr(c) for c in range(ord('A'), ord('Z') + 1)] + \
              [chr(c) for c in range(ord('0'), ord('9') + 1)] + ['_', '-']

# Disaster scenario labels
SCENARIO_NAMES = {
    1: "Delta Flood",
    2: "Mountain Earthquake",
    3: "Coastal Cyclone",
    4: "Urban Flash Flood",
    5: "Landslide Corridor",
    6: "Outbreak Camp"
}

# 20 standard sheet / table names
TABLE_NAMES = [
    "cases",
    "crates",
    "locations",
    "roads",
    "waves",
    "radio_log",
    "radio_patterns",
    "radio_reports",
    "windows",
    "incidents",
    "sites",
    "tour",
    "pipeline_dims",
    "drum_prices",
    "sensor_edges",
    "sensor_cover",
    "safety_rules",
    "safety_planted",
    "rations",
    "claims"
]
