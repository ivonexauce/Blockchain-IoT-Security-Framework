"""
blockchain_explorer.py — Live on-chain event viewer
Fetches and displays security events from the AuditLog contract.
"""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

AUDIT_LOG_ABI = [
    {
        "inputs": [{"internalType": "uint256", "name": "eventId", "type": "uint256"}],
        "name": "getEvent",
        "outputs": [{
            "components": [
                {"internalType": "uint256", "name": "eventId", "type": "uint256"},
                {"internalType": "string", "name": "deviceId", "type": "string"},
                {"internalType": "uint8", "name": "severity", "type": "uint8"},
                {"internalType": "string", "name": "eventType", "type": "string"},
                {"internalType": "bytes32", "name": "payloadHash", "type": "bytes32"},
                {"internalType": "uint256", "name": "anomalyScore", "type": "uint256"},
                {"internalType": "address", "name": "reportedBy", "type": "address"},
                {"internalType": "uint256", "name": "timestamp", "type": "uint256"},
            ],
            "internalType": "struct AuditLog.SecurityEvent",
            "name": "",
            "type": "tuple",
        }],
        "stateMutability": "view",
        "type": "function",
    },
    {
        "inputs": [],
        "name": "totalEvents",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function",
    },
]

SEVERITY_LABELS = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]


class BlockchainExplorer:
    def __init__(self):
        self.contract = None
        self._load_contract()

    def _load_contract(self):
        try:
            from blockchain.web3_client import Web3Client
            client = Web3Client()
            if not client.is_connected:
                print("[WARN] No Ethereum connection for explorer")
                return
            if os.path.exists("artifacts/deployment.json"):
                with open("artifacts/deployment.json") as f:
                    artifacts = json.load(f)
                addr = artifacts["AuditLog"]["address"]
                self.contract = client.get_contract(addr, AUDIT_LOG_ABI)
        except Exception as e:
            print(f"[WARN] Blockchain explorer init: {e}")

    def get_total_events(self) -> int:
        if not self.contract:
            return 0
        try:
            return self.contract.functions.totalEvents().call()
        except Exception:
            return 0

    def get_event(self, event_id: int) -> dict | None:
        if not self.contract:
            return None
        try:
            ev = self.contract.functions.getEvent(event_id).call()
            return {
                "event_id": ev[0],
                "device_id": ev[1],
                "severity": SEVERITY_LABELS[ev[2]] if ev[2] < len(SEVERITY_LABELS) else "UNKNOWN",
                "event_type": ev[3],
                "anomaly_score": ev[5] / 10000.0,
                "reported_by": ev[6],
                "timestamp": ev[7],
            }
        except Exception:
            return None

    def get_recent_events(self, limit: int = 50) -> list[dict]:
        total = self.get_total_events()
        events = []
        for eid in range(max(1, total - limit + 1), total + 1):
            ev = self.get_event(eid)
            if ev:
                events.append(ev)
        return events
