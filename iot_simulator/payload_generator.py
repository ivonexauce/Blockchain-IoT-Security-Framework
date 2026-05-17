"""
payload_generator.py — Realistic MQTT payload builder
Utilities for constructing and serializing IoT device payloads.
"""

import json
import random
from datetime import datetime, timezone
from typing import Any


def build_payload(
    device_id: str,
    device_type: str,
    measurements: dict[str, Any],
    anomaly_injected: bool = False,
) -> str:
    payload = {
        "device_id": device_id,
        "type": device_type,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        **measurements,
        "anomaly_injected": anomaly_injected,
    }
    return json.dumps(payload)


def parse_payload(raw: str) -> dict[str, Any]:
    return json.loads(raw)


def inject_noise(value: float, noise_pct: float = 0.01) -> float:
    return round(value * (1 + random.uniform(-noise_pct, noise_pct)), 4)


def severity_from_score(score: float) -> str:
    if score < -0.3:
        return "CRITICAL"
    elif score < -0.2:
        return "HIGH"
    elif score < -0.1:
        return "MEDIUM"
    return "LOW"
