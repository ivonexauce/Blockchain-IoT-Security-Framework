"""
smart_meter.py — Energy usage simulator
Publishes energy consumption data with occasional surge anomalies.
"""

import random
from .payload_generator import build_payload

DEVICE_TYPE = "smart_meter"


def generate_reading(device_id: str, inject_anomaly: bool = False) -> str:
    anomaly = inject_anomaly if inject_anomaly else random.random() < 0.04
    usage = round(random.uniform(40, 65), 2) if anomaly else round(random.uniform(1, 5), 2)
    return build_payload(
        device_id=device_id,
        device_type=DEVICE_TYPE,
        measurements={
            "energy_kwh": usage,
            "voltage": round(random.uniform(218, 242), 1),
        },
        anomaly_injected=anomaly,
    )


def get_anomaly_threshold() -> float:
    return 50.0
