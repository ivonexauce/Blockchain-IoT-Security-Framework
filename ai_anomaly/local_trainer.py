"""
local_trainer.py — Edge node local model trainer
Trains an Isolation Forest model on edge-collected IoT data for federated learning.
"""

import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib
import os
import json
from datetime import datetime, timezone


class LocalTrainer:
    def __init__(self, node_id: str, contamination: float = 0.05):
        self.node_id = node_id
        self.model = IsolationForest(
            n_estimators=100,
            contamination=contamination,
            random_state=42,
            n_jobs=-1,
        )
        self.scaler = StandardScaler()
        self.buffer: list[np.ndarray] = []
        self.checkpoint_dir = f"checkpoints/{node_id}"
        os.makedirs(self.checkpoint_dir, exist_ok=True)

    def add_sample(self, features: np.ndarray):
        self.buffer.append(features)

    def train(self) -> dict:
        if len(self.buffer) < 10:
            return {"status": "insufficient_samples", "count": len(self.buffer)}
        X = np.vstack(self.buffer)
        X_scaled = self.scaler.fit_transform(X)
        self.model.fit(X_scaled)
        self._save_checkpoint(X)
        result = {
            "node_id": self.node_id,
            "status": "trained",
            "samples": len(self.buffer),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        self.buffer.clear()
        return result

    def get_gradients(self) -> dict:
        if not hasattr(self.model, "estimators_"):
            return {}
        return {
            "node_id": self.node_id,
            "n_estimators": len(self.model.estimators_),
            "contamination": self.model.contamination,
            "offsets": [est.offset_ for est in self.model.estimators_],
            "sample_count": len(self.buffer),
        }

    def _save_checkpoint(self, X: np.ndarray):
        model_path = os.path.join(self.checkpoint_dir, "model.pkl")
        scaler_path = os.path.join(self.checkpoint_dir, "scaler.pkl")
        joblib.dump(self.model, model_path)
        joblib.dump(self.scaler, scaler_path)
        meta = {
            "node_id": self.node_id,
            "samples": len(self.buffer),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        with open(os.path.join(self.checkpoint_dir, "meta.json"), "w") as f:
            json.dump(meta, f)
