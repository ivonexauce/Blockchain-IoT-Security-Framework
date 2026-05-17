"""
temperature_sensor.py — Temperature anomaly simulator
Publishes temperature readings with occasional spike anomalies.
"""

import random
from datetime import datetime
from .payload_generator import build_payload

DEVICE_TYPE = "temperature_sensor"


def generate_reading(device_id: str, inject_anomaly: bool = False) -> str:
    anomaly = inject_anomaly if inject_anomaly else random.random() < 0.05
    temp = round(random.uniform(75, 95), 2) if anomaly else round(random.uniform(20, 25), 2)
    return build_payload(
        device_id=device_id,
        device_type=DEVICE_TYPE,
        measurements={
            "temperature_c": temp,
            "humidity_pct": round(random.uniform(30, 70), 2),
        },
        anomaly_injected=anomaly,
    )


def get_anomaly_threshold() -> float:
    return 80.0
