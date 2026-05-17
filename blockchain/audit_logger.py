"""
audit_logger.py — Blockchain Audit Logger
Connects AI anomaly detection output to on-chain AuditLog contract.
"""

import json
import hashlib
from web3 import Web3
from datetime import datetime, timezone
from typing import Optional

# Connect to local Hardhat/Ganache node
RPC_URL = "http://127.0.0.1:8545"
AUDIT_LOG_ADDRESS = "0x0000000000000000000000000000000000000000"  # Set after deploy

AUDIT_LOG_ABI = [
    {
        "inputs": [
            {"internalType": "string", "name": "deviceId", "type": "string"},
            {"internalType": "uint8", "name": "severity", "type": "uint8"},
            {"internalType": "string", "name": "eventType", "type": "string"},
            {"internalType": "bytes32", "name": "payloadHash", "type": "bytes32"},
            {"internalType": "int256", "name": "anomalyScore", "type": "int256"},
        ],
        "name": "logEvent",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "nonpayable",
        "type": "function",
    },
    {
        "inputs": [{"internalType": "uint256", "name": "eventId", "type": "uint256"}],
        "name": "getEvent",
        "outputs": [
            {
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
            }
        ],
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

SEVERITY_MAP = {"LOW": 0, "MEDIUM": 1, "HIGH": 2, "CRITICAL": 3, "NORMAL": 0}


class BlockchainAuditLogger:
    def __init__(self):
        self.w3 = Web3(Web3.HTTPProvider(RPC_URL))
        self.account = None
        self.contract = None
        self._connect()
        if self.w3.is_connected() and self.w3.eth.accounts:
            self.account = self.w3.eth.accounts[0]

    def _connect(self):
        if not self.w3.is_connected():
            print("[ERROR] Cannot connect to Ethereum node. Is Hardhat running?")
            return
        print(f"[✓] Connected to Ethereum node. Block: {self.w3.eth.block_number}")

        if AUDIT_LOG_ADDRESS != "0x" + "0" * 40:
            self.contract = self.w3.eth.contract(
                address=Web3.to_checksum_address(AUDIT_LOG_ADDRESS),
                abi=AUDIT_LOG_ABI,
            )
            print(f"[✓] AuditLog contract loaded at {AUDIT_LOG_ADDRESS}")
        else:
            print("[WARN] AuditLog contract address not set. Run deploy.py first.")

    def hash_payload(self, payload: dict) -> bytes:
        raw = json.dumps(payload, sort_keys=True).encode()
        return hashlib.sha256(raw).digest()[:32]

    def log_anomaly(
        self,
        device_id: str,
        severity: str,
        event_type: str,
        payload: dict,
        anomaly_score: float,
    ) -> Optional[str]:
        if not self.contract or not self.account:
            print("[WARN] Contract not ready. Logging to local file instead.")
            self._local_fallback(device_id, severity, event_type, payload, anomaly_score)
            return None

        severity_int = SEVERITY_MAP.get(severity.upper(), 0)
        payload_hash = self.hash_payload(payload)
        score_int = int(anomaly_score * 10000)

        try:
            tx = self.contract.functions.logEvent(
                device_id,
                severity_int,
                event_type,
                payload_hash,
                score_int,
            ).transact({"from": self.account, "gas": 300000})

            receipt = self.w3.eth.wait_for_transaction_receipt(tx)
            tx_hash = receipt.transactionHash.hex()
            print(f"[⛓️  ON-CHAIN] Event logged | TX: {tx_hash[:16]}... | Device: {device_id} | {severity}")
            return tx_hash

        except Exception as e:
            print(f"[ERROR] Blockchain logging failed: {e}")
            self._local_fallback(device_id, severity, event_type, payload, anomaly_score)
            return None

    def _local_fallback(self, device_id, severity, event_type, payload, score):
        log_entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "device_id": device_id,
            "severity": severity,
            "event_type": event_type,
            "anomaly_score": score,
            "fallback": True,
        }
        with open("audit_fallback.jsonl", "a") as f:
            f.write(json.dumps(log_entry) + "\n")

    def get_total_events(self) -> int:
        if not self.contract:
            return 0
        return self.contract.functions.totalEvents().call()

    def get_event(self, event_id: int) -> Optional[dict]:
        if not self.contract:
            return None
        try:
            ev = self.contract.functions.getEvent(event_id).call()
            return {
                "event_id": ev[0],
                "device_id": ev[1],
                "severity": ev[2],
                "event_type": ev[3],
                "anomaly_score": ev[5],
                "reported_by": ev[6],
                "timestamp": datetime.utcfromtimestamp(ev[7]).isoformat(),
            }
        except Exception as e:
            print(f"[ERROR] getEvent failed: {e}")
            return None


if __name__ == "__main__":
    logger = BlockchainAuditLogger()
    total = logger.get_total_events()
    print(f"[INFO] Total on-chain events: {total}")

    # Test log
    test_payload = {"device_id": "TEMP_SENSOR-0001", "temperature_c": 87.5}
    logger.log_anomaly(
        device_id="TEMP_SENSOR-0001",
        severity="HIGH",
        event_type="TEMPERATURE_SPIKE",
        payload=test_payload,
        anomaly_score=-0.35,
    )
