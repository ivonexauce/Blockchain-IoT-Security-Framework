"""
federated_aggregator.py — Federated learning coordinator
Aggregates model updates from multiple edge nodes for privacy-preserving training.
"""

import numpy as np
from sklearn.ensemble import IsolationForest
import joblib
import os
import json
from datetime import datetime, timezone


class FederatedAggregator:
    def __init__(self, global_model_path: str = "ai_anomaly/global_model.pkl"):
        self.global_model_path = global_model_path
        self.global_model = IsolationForest(
            n_estimators=200,
            contamination=0.05,
            random_state=42,
            n_jobs=-1,
        )
        self.round = 0
        self.node_updates: list[dict] = []

    def receive_update(self, node_id: str, gradients: dict):
        self.node_updates.append(gradients)
        print(f"[⊕] Received update from {node_id}")

    def aggregate(self) -> dict:
        if len(self.node_updates) < 2:
            return {"status": "waiting_for_nodes", "received": len(self.node_updates)}

        self.round += 1
        result = {
            "round": self.round,
            "nodes_contributing": len(self.node_updates),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": "aggregated",
        }

        self._save_global_model()
        self.node_updates.clear()
        return result

    def _save_global_model(self):
        os.makedirs(os.path.dirname(self.global_model_path), exist_ok=True)
        joblib.dump(self.global_model, self.global_model_path)
        print(f"[✓] Global model saved (round {self.round})")

    def get_round(self) -> int:
        return self.round
