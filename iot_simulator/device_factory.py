"""
device_factory.py — Virtual IoT Device Factory
Generates and manages multiple simulated IoT devices publishing to MQTT broker.
"""

import os
import time
import random
import json
import threading
import paho.mqtt.client as mqtt
from datetime import datetime, timezone

BROKER_HOST = os.getenv("BROKER_HOST", "localhost")
BROKER_PORT = int(os.getenv("BROKER_PORT", "1883"))

DEVICE_TYPES = ["temperature_sensor", "smart_meter", "industrial_plc", "cctv_node"]


def generate_device_id(device_type: str, index: int) -> str:
    return f"{device_type.upper()}-{index:04d}"


def generate_temperature_payload(device_id: str) -> dict:
    """Normal range 20-25°C; anomaly spikes above 80°C."""
    anomaly = random.random() < 0.05
    temp = round(random.uniform(75, 90), 2) if anomaly else round(random.uniform(20, 25), 2)
    return {
        "device_id": device_id,
        "type": "temperature_sensor",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temperature_c": temp,
        "humidity_pct": round(random.uniform(30, 70), 2),
        "anomaly_injected": anomaly,
    }


def generate_smart_meter_payload(device_id: str) -> dict:
    """Normal 1-5 kWh; anomaly spikes above 50 kWh."""
    anomaly = random.random() < 0.04
    usage = round(random.uniform(40, 60), 2) if anomaly else round(random.uniform(1, 5), 2)
    return {
        "device_id": device_id,
        "type": "smart_meter",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "energy_kwh": usage,
        "voltage": round(random.uniform(218, 242), 1),
        "anomaly_injected": anomaly,
    }


def generate_plc_payload(device_id: str) -> dict:
    """Normal commands; anomaly injects unknown command codes."""
    normal_commands = ["START", "STOP", "STATUS", "RESET"]
    anomaly = random.random() < 0.03
    command = f"CMD_{random.randint(900, 999)}" if anomaly else random.choice(normal_commands)
    return {
        "device_id": device_id,
        "type": "industrial_plc",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "command": command,
        "register_value": random.randint(0, 65535),
        "anomaly_injected": anomaly,
    }


def generate_cctv_payload(device_id: str) -> dict:
    """Normal bandwidth 1-5 Mbps; anomaly floods at 100+ Mbps."""
    anomaly = random.random() < 0.04
    bandwidth = round(random.uniform(80, 150), 2) if anomaly else round(random.uniform(1, 5), 2)
    return {
        "device_id": device_id,
        "type": "cctv_node",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "bandwidth_mbps": bandwidth,
        "motion_detected": random.choice([True, False]),
        "anomaly_injected": anomaly,
    }


PAYLOAD_GENERATORS = {
    "temperature_sensor": generate_temperature_payload,
    "smart_meter": generate_smart_meter_payload,
    "industrial_plc": generate_plc_payload,
    "cctv_node": generate_cctv_payload,
}


class IoTDevice(threading.Thread):
    def __init__(self, device_id: str, device_type: str, interval: float = 2.0):
        super().__init__(daemon=True)
        self.device_id = device_id
        self.device_type = device_type
        self.interval = interval
        self.client = mqtt.Client(client_id=device_id)
        self.topic = f"iot/{device_type}/{device_id}"
        self.running = True

    def run(self):
        try:
            self.client.connect(BROKER_HOST, BROKER_PORT, 60)
            self.client.loop_start()
            print(f"[+] Device {self.device_id} online → topic: {self.topic}")
            while self.running:
                payload = PAYLOAD_GENERATORS[self.device_type](self.device_id)
                self.client.publish(self.topic, json.dumps(payload))
                if payload.get("anomaly_injected"):
                    print(f"[⚠️  ANOMALY] {self.device_id}: {json.dumps(payload)}")
                time.sleep(self.interval)
        except Exception as e:
            print(f"[ERROR] Device {self.device_id}: {e}")

    def stop(self):
        self.running = False
        self.client.loop_stop()
        self.client.disconnect()


def launch_device_fleet(num_devices: int = 10):
    devices = []
    for i in range(num_devices):
        dtype = random.choice(DEVICE_TYPES)
        did = generate_device_id(dtype, i + 1)
        interval = round(random.uniform(1.5, 4.0), 1)
        device = IoTDevice(device_id=did, device_type=dtype, interval=interval)
        devices.append(device)
        device.start()
    return devices


if __name__ == "__main__":
    print("=" * 60)
    print("  IoT Device Fleet Simulator — UMBA Consulting Engineers")
    print("=" * 60)
    fleet = launch_device_fleet(num_devices=12)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[!] Shutting down device fleet...")
        for d in fleet:
            d.stop()
        print("[✓] All devices offline.")
