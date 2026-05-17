"""
isolation_forest.py — Unsupervised IoT Anomaly Detector
Uses Isolation Forest for real-time detection on MQTT message streams.
"""

import json
import os
import numpy as np
import paho.mqtt.client as mqtt
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib
from datetime import datetime, timezone

MODEL_PATH = "ai_anomaly/isolation_forest_model.pkl"
SCALER_PATH = "ai_anomaly/scaler.pkl"
BROKER_HOST = os.getenv("BROKER_HOST", "localhost")
BROKER_PORT = int(os.getenv("BROKER_PORT", "1883"))
SUBSCRIBE_TOPIC = "iot/#"

# Alert severity thresholds
SCORE_THRESHOLDS = {"HIGH": -0.3, "MEDIUM": -0.1}


def extract_features(payload: dict) -> np.ndarray:
    """Extract numeric features from any IoT device payload."""
    features = [
        payload.get("temperature_c", 0),
        payload.get("humidity_pct", 0),
        payload.get("energy_kwh", 0),
        payload.get("voltage", 0),
        payload.get("bandwidth_mbps", 0),
        payload.get("register_value", 0),
        1 if payload.get("motion_detected") else 0,
        1 if payload.get("command", "").startswith("CMD_") else 0,
    ]
    return np.array(features).reshape(1, -1)


def score_to_severity(score: float) -> str:
    if score < SCORE_THRESHOLDS["HIGH"]:
        return "HIGH"
    elif score < SCORE_THRESHOLDS["MEDIUM"]:
        return "MEDIUM"
    return "LOW"


class IsolationForestDetector:
    def __init__(self, contamination: float = 0.05):
        self.contamination = contamination
        self.model = IsolationForest(
            n_estimators=200,
            contamination=contamination,
            random_state=42,
            n_jobs=-1,
        )
        self.scaler = StandardScaler()
        self.is_fitted = False
        self.buffer = []
        self.buffer_size = 100  # Collect before initial fit
        self.alert_log = []

    def fit_on_buffer(self):
        if len(self.buffer) < self.buffer_size:
            return
        X = np.vstack(self.buffer)
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled)
        self.is_fitted = True
        self.save_model()
        print(f"[✓] Model fitted on {len(self.buffer)} samples.")

    def predict(self, features: np.ndarray, device_id: str, payload: dict) -> dict:
        if not self.is_fitted:
            self.buffer.append(features)
            self.fit_on_buffer()
            return {"status": "buffering", "samples": len(self.buffer)}

        scaled = self.scaler.transform(features)
        prediction = self.model.predict(scaled)[0]  # 1=normal, -1=anomaly
        score = self.model.score_samples(scaled)[0]
        severity = score_to_severity(score)
        is_anomaly = prediction == -1

        result = {
            "device_id": device_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "is_anomaly": is_anomaly,
            "anomaly_score": round(float(score), 4),
            "severity": severity if is_anomaly else "NORMAL",
            "payload_snapshot": payload,
        }

        if is_anomaly:
            self.alert_log.append(result)
            print(
                f"[🚨 ALERT] {severity} | Device: {device_id} | Score: {score:.4f}"
            )

        return result

    def save_model(self):
        joblib.dump(self.model, MODEL_PATH)
        joblib.dump(self.scaler, SCALER_PATH)

    def load_model(self):
        if os.path.exists(MODEL_PATH) and os.path.exists(SCALER_PATH):
            self.model = joblib.load(MODEL_PATH)
            self.scaler = joblib.load(SCALER_PATH)
            self.is_fitted = True
            print("[✓] Pre-trained model loaded.")


# Global detector instance
detector = IsolationForestDetector()


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print(f"[✓] Connected to MQTT broker. Subscribing to: {SUBSCRIBE_TOPIC}")
        client.subscribe(SUBSCRIBE_TOPIC)
    else:
        print(f"[ERROR] Connection failed with code {rc}")


def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        device_id = payload.get("device_id", "UNKNOWN")
        features = extract_features(payload)
        result = detector.predict(features, device_id, payload)
        if result.get("is_anomaly"):
            # In full system: forward to blockchain logger here
            pass
    except Exception as e:
        print(f"[ERROR] Message processing failed: {e}")


if __name__ == "__main__":
    import time
    print("=" * 60)
    print("  Isolation Forest Anomaly Detector — UMBA Security Framework")
    print("=" * 60)
    detector.load_model()

    client = mqtt.Client(client_id="anomaly-detector-IF")
    client.on_connect = on_connect
    client.on_message = on_message

    while True:
        try:
            client.connect(BROKER_HOST, BROKER_PORT, 60)
            break
        except Exception as e:
            print(f"[RETRY] MQTT broker not ready: {e}. Retrying in 3s...")
            time.sleep(3)

    print("[*] Listening for IoT events...")
    client.loop_forever()
