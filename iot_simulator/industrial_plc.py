"""
industrial_plc.py — PLC command injection simulator
Publishes PLC status with occasional unknown command injection anomalies.
"""

import random
from .payload_generator import build_payload

DEVICE_TYPE = "industrial_plc"
NORMAL_COMMANDS = ["START", "STOP", "STATUS", "RESET", "IDLE", "CALIBRATE"]


def generate_reading(device_id: str, inject_anomaly: bool = False) -> str:
    anomaly = inject_anomaly if inject_anomaly else random.random() < 0.03
    command = f"CMD_{random.randint(900, 999)}" if anomaly else random.choice(NORMAL_COMMANDS)
    return build_payload(
        device_id=device_id,
        device_type=DEVICE_TYPE,
        measurements={
            "command": command,
            "register_value": random.randint(0, 65535),
        },
        anomaly_injected=anomaly,
    )


def get_anomaly_threshold() -> str:
    return "CMD_"
