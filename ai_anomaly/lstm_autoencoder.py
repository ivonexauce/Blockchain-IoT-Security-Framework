"""
lstm_autoencoder.py — Deep Learning Time-Series Anomaly Detector
Reconstructs normal IoT data patterns; high reconstruction error = anomaly.
"""

import os
import numpy as np
import json
import paho.mqtt.client as mqtt
from collections import deque
from datetime import datetime

try:
    import torch
    import torch.nn as nn
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    print("[WARN] PyTorch not installed. LSTM detector will run in mock mode.")

BROKER_HOST = os.getenv("BROKER_HOST", "localhost")
BROKER_PORT = int(os.getenv("BROKER_PORT", "1883"))
SEQUENCE_LENGTH = 20
FEATURE_DIM = 8
RECONSTRUCTION_THRESHOLD = 0.05  # MSE threshold for anomaly


class LSTMAutoencoder(nn.Module if TORCH_AVAILABLE else object):
    def __init__(self, input_dim: int = FEATURE_DIM, hidden_dim: int = 64, latent_dim: int = 16):
        if TORCH_AVAILABLE:
            super().__init__()
        self.encoder = nn.LSTM(input_dim, hidden_dim, batch_first=True) if TORCH_AVAILABLE else None
        self.latent = nn.Linear(hidden_dim, latent_dim) if TORCH_AVAILABLE else None
        self.decoder_input = nn.Linear(latent_dim, hidden_dim) if TORCH_AVAILABLE else None
        self.decoder = nn.LSTM(hidden_dim, input_dim, batch_first=True) if TORCH_AVAILABLE else None

    def forward(self, x):
        enc_out, _ = self.encoder(x)
        latent = self.latent(enc_out[:, -1, :])
        dec_in = self.decoder_input(latent).unsqueeze(1).repeat(1, x.size(1), 1)
        dec_out, _ = self.decoder(dec_in)
        return dec_out


class LSTMAnomalyDetector:
    def __init__(self):
        self.sequences: dict = {}  # Per-device rolling windows
        self.model = LSTMAutoencoder() if TORCH_AVAILABLE else None
        self.threshold = RECONSTRUCTION_THRESHOLD
        self.alert_count = 0

    def extract_features(self, payload: dict) -> list:
        return [
            payload.get("temperature_c", 0) / 100.0,
            payload.get("humidity_pct", 0) / 100.0,
            payload.get("energy_kwh", 0) / 100.0,
            payload.get("voltage", 0) / 250.0,
            payload.get("bandwidth_mbps", 0) / 200.0,
            payload.get("register_value", 0) / 65535.0,
            1.0 if payload.get("motion_detected") else 0.0,
            1.0 if payload.get("command", "").startswith("CMD_") else 0.0,
        ]

    def update_sequence(self, device_id: str, features: list):
        if device_id not in self.sequences:
            self.sequences[device_id] = deque(maxlen=SEQUENCE_LENGTH)
        self.sequences[device_id].append(features)

    def compute_reconstruction_error(self, device_id: str) -> float:
        seq = self.sequences.get(device_id)
        if not seq or len(seq) < SEQUENCE_LENGTH:
            return 0.0

        if not TORCH_AVAILABLE:
            # Mock: use variance as proxy
            arr = np.array(list(seq))
            return float(np.var(arr))

        import torch
        x = torch.tensor([list(seq)], dtype=torch.float32)
        with torch.no_grad():
            x_hat = self.model(x)
            mse = nn.MSELoss()(x_hat, x).item()
        return mse

    def detect(self, payload: dict, device_id: str) -> dict:
        features = self.extract_features(payload)
        self.update_sequence(device_id, features)
        error = self.compute_reconstruction_error(device_id)
        is_anomaly = error > self.threshold

        result = {
            "device_id": device_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "detector": "LSTM_Autoencoder",
            "reconstruction_error": round(error, 6),
            "threshold": self.threshold,
            "is_anomaly": is_anomaly,
            "severity": "HIGH" if error > self.threshold * 3 else ("MEDIUM" if is_anomaly else "NORMAL"),
        }

        if is_anomaly:
            self.alert_count += 1
            print(
                f"[🔴 LSTM ALERT] Device: {device_id} | "
                f"Recon Error: {error:.6f} | Severity: {result['severity']}"
            )

        return result


lstm_detector = LSTMAnomalyDetector()


def on_connect(client, userdata, flags, rc):
    if rc == 0:
        client.subscribe("iot/#")
        print("[✓] LSTM Detector subscribed to iot/#")


def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        device_id = payload.get("device_id", "UNKNOWN")
        lstm_detector.detect(payload, device_id)
    except Exception as e:
        print(f"[ERROR] {e}")


if __name__ == "__main__":
    print("=" * 60)
    print("  LSTM Autoencoder Detector — UMBA Security Framework")
    print("=" * 60)
    client = mqtt.Client(client_id="anomaly-detector-LSTM")
    client.on_connect = on_connect
    client.on_message = on_message
    client.connect(BROKER_HOST, BROKER_PORT, 60)
    client.loop_forever()
