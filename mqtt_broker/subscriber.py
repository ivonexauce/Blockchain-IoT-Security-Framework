"""
subscriber.py — Alert subscriber & forwarder
Listens for anomaly alerts on MQTT and forwards them to the blockchain logger.
"""

import json
import os
import sys
import paho.mqtt.client as mqtt

BROKER_HOST = os.getenv("BROKER_HOST", "localhost")
BROKER_PORT = int(os.getenv("BROKER_PORT", "1883"))
SUBSCRIBE_TOPIC = "iot/anomalies/#"

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from blockchain.audit_logger import BlockchainAuditLogger

audit_logger = None


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"[✓] Subscriber connected. Subscribing to {SUBSCRIBE_TOPIC}")
        client.subscribe(SUBSCRIBE_TOPIC)
    else:
        print(f"[ERROR] Connection failed: {rc}")


def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        device_id = payload.get("device_id", "UNKNOWN")
        severity = payload.get("severity", "LOW")
        anomaly_score = payload.get("anomaly_score", 0)

        if audit_logger:
            audit_logger.log_anomaly(
                device_id=device_id,
                severity=severity,
                event_type=payload.get("event_type", "ANOMALY"),
                payload=payload,
                anomaly_score=anomaly_score,
            )

        print(f"[→] Forwarded alert | Device: {device_id} | Severity: {severity}")

    except Exception as e:
        print(f"[ERROR] Subscriber processing: {e}")


if __name__ == "__main__":
    print("=" * 60)
    print("  MQTT Alert Subscriber — Blockchain Forwarder")
    print("=" * 60)

    audit_logger = BlockchainAuditLogger()

    client = mqtt.Client(client_id="alert-subscriber")
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(BROKER_HOST, BROKER_PORT, 60)
    client.loop_forever()
