"""
test_anomaly.py — Unit tests for AI anomaly detection models
"""

import sys
import os
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from ai_anomaly.isolation_forest import (
    extract_features, score_to_severity, IsolationForestDetector, SCORE_THRESHOLDS,
)
from ai_anomaly.lstm_autoencoder import LSTMAnomalyDetector, SEQUENCE_LENGTH
from ai_anomaly.feature_extractor import extract_numeric, extract_raw


class TestIsolationForest:
    def setup_method(self):
        self.detector = IsolationForestDetector()
        self.normal_payload = {
            "device_id": "TEMP-0001",
            "temperature_c": 22.5,
            "humidity_pct": 55,
            "energy_kwh": 2.5,
            "voltage": 230,
            "bandwidth_mbps": 3.0,
            "register_value": 100,
            "motion_detected": False,
            "command": "STATUS",
        }
        self.anomaly_payload = {
            "device_id": "TEMP-0001",
            "temperature_c": 87.5,
            "humidity_pct": 45,
            "energy_kwh": 55.0,
            "voltage": 230,
            "bandwidth_mbps": 120.0,
            "register_value": 99999,
            "motion_detected": True,
            "command": "CMD_999",
        }

    def test_extract_features_shape(self):
        feats = extract_features(self.normal_payload)
        assert feats.shape == (1, 8), f"Expected (1,8), got {feats.shape}"

    def test_score_to_severity(self):
        assert score_to_severity(-0.4) == "HIGH"
        assert score_to_severity(-0.2) == "MEDIUM"
        assert score_to_severity(-0.05) == "LOW"

    def test_detector_buffering(self):
        result = self.detector.predict(
            extract_features(self.normal_payload), "TEMP-0001", self.normal_payload
        )
        assert result["status"] == "buffering"

    def test_detector_fit_and_predict(self):
        X = np.random.randn(150, 8)
        self.detector.buffer = [X[i] for i in range(100)]
        self.detector.fit_on_buffer()
        assert self.detector.is_fitted
        result = self.detector.predict(
            extract_features(self.anomaly_payload), "TEMP-0001", self.anomaly_payload
        )
        assert "is_anomaly" in result
        assert "severity" in result


class TestLSTMDetector:
    def setup_method(self):
        self.detector = LSTMAnomalyDetector()

    def test_extract_features_length(self):
        payload = {"temperature_c": 22.5, "humidity_pct": 55, "energy_kwh": 2.5,
                   "voltage": 230, "bandwidth_mbps": 3, "register_value": 100,
                   "motion_detected": False, "command": "STATUS"}
        feats = self.detector.extract_features(payload)
        assert len(feats) == 8

    def test_detect_returns_result(self):
        payload = {"device_id": "TEMP-0001", "temperature_c": 22.5, "humidity_pct": 55,
                   "energy_kwh": 2.5, "voltage": 230, "bandwidth_mbps": 3,
                   "register_value": 100, "motion_detected": False, "command": "STATUS"}
        result = self.detector.detect(payload, "TEMP-0001")
        assert result["detector"] == "LSTM_Autoencoder"
        assert "is_anomaly" in result


class TestFeatureExtractor:
    def test_extract_numeric(self):
        payload = {"temperature_c": 50, "humidity_pct": 50, "energy_kwh": 50,
                   "voltage": 225, "bandwidth_mbps": 100, "register_value": 32768,
                   "motion_detected": True, "command": "CMD_999"}
        feats = extract_numeric(payload)
        assert len(feats) == 8
        assert 0 <= feats[0] <= 1  # normalised temperature

    def test_extract_raw(self):
        payload = {"temperature_c": 22.5}
        feats = extract_raw(payload)
        assert feats.shape == (1, 8)
