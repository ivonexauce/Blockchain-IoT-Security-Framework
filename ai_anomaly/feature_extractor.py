"""
feature_extractor.py — IoT feature engineering pipeline
Extracts and normalises numeric features from IoT MQTT payloads.
"""

import numpy as np
from typing import Any

NUMERIC_FIELDS = {
    "temperature_c": (0, 100),
    "humidity_pct": (0, 100),
    "energy_kwh": (0, 100),
    "voltage": (200, 250),
    "bandwidth_mbps": (0, 200),
    "register_value": (0, 65535),
}

BOOLEAN_FIELDS = ["motion_detected"]
COMMAND_PREFIX_FIELDS = ["command"]


def extract_numeric(payload: dict[str, Any]) -> np.ndarray:
    values = []
    for field, (lo, hi) in NUMERIC_FIELDS.items():
        raw = float(payload.get(field, 0))
        normalised = (raw - lo) / (hi - lo) if hi != lo else 0
        values.append(round(normalised, 6))
    for field in BOOLEAN_FIELDS:
        values.append(1.0 if payload.get(field) else 0.0)
    for field in COMMAND_PREFIX_FIELDS:
        cmd = str(payload.get(field, ""))
        values.append(1.0 if cmd.startswith("CMD_") else 0.0)
    return np.array(values, dtype=np.float32)


def extract_raw(payload: dict[str, Any]) -> np.ndarray:
    values = [
        float(payload.get(k, 0)) for k in NUMERIC_FIELDS
    ]
    for field in BOOLEAN_FIELDS:
        values.append(1.0 if payload.get(field) else 0.0)
    for field in COMMAND_PREFIX_FIELDS:
        cmd = str(payload.get(field, ""))
        values.append(1.0 if cmd.startswith("CMD_") else 0.0)
    return np.array(values, dtype=np.float32).reshape(1, -1)
