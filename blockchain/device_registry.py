"""
device_registry.py — On-chain device identity manager
Registers, authorises, and manages IoT device identities on the blockchain.
"""

import os
import json
from web3 import Web3
from .web3_client import Web3Client

REGISTRY_ABI = [
    {
        "inputs": [
            {"internalType": "string", "name": "deviceId", "type": "string"},
            {"internalType": "string", "name": "deviceType", "type": "string"},
        ],
        "name": "registerDevice",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function",
    },
    {
        "inputs": [{"internalType": "string", "name": "deviceId", "type": "string"}],
        "name": "isAuthorized",
        "outputs": [{"internalType": "bool", "name": "", "type": "bool"}],
        "stateMutability": "view",
        "type": "function",
    },
    {
        "inputs": [{"internalType": "string", "name": "deviceId", "type": "string"}],
        "name": "recordAlert",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function",
    },
    {
        "inputs": [{"internalType": "string", "name": "deviceId", "type": "string"}],
        "name": "heartbeat",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function",
    },
    {
        "inputs": [{"internalType": "string", "name": "deviceId", "type": "string"}],
        "name": "getDevice",
        "outputs": [
            {"internalType": "string", "name": "", "type": "string"},
            {"internalType": "string", "name": "", "type": "string"},
            {"internalType": "uint8", "name": "", "type": "uint8"},
            {"internalType": "uint256", "name": "", "type": "uint256"},
            {"internalType": "uint256", "name": "", "type": "uint256"},
        ],
        "stateMutability": "view",
        "type": "function",
    },
    {
        "inputs": [],
        "name": "totalDevices",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function",
    },
]

DEVICE_REGISTRY_ADDRESS = os.getenv(
    "REGISTRY_CONTRACT_ADDRESS",
    "0x0000000000000000000000000000000000000000",
)


class DeviceRegistry:
    def __init__(self):
        self.client = Web3Client()
        self.contract = None
        self._load_contract()

    def _load_contract(self):
        if DEVICE_REGISTRY_ADDRESS == "0x" + "0" * 40:
            print("[WARN] DeviceRegistry address not set. Run deploy.py first.")
            return
        if not self.client.is_connected:
            return
        self.contract = self.client.get_contract(DEVICE_REGISTRY_ADDRESS, REGISTRY_ABI)
        if self.contract:
            print(f"[✓] DeviceRegistry loaded at {DEVICE_REGISTRY_ADDRESS}")

    def register_device(self, device_id: str, device_type: str) -> bool:
        if not self.contract:
            print("[WARN] Contract not deployed. Registering locally.")
            self._local_register(device_id, device_type)
            return False
        try:
            tx = self.contract.functions.registerDevice(device_id, device_type).transact({
                "from": self.client.account,
                "gas": 200000,
            })
            self.client.w3.eth.wait_for_transaction_receipt(tx)
            print(f"[✓] Device {device_id} registered on-chain")
            return True
        except Exception as e:
            print(f"[ERROR] registerDevice failed: {e}")
            return False

    def is_authorized(self, device_id: str) -> bool:
        if not self.contract:
            return True
        try:
            return self.contract.functions.isAuthorized(device_id).call()
        except Exception:
            return True

    def record_alert(self, device_id: str) -> bool:
        if not self.contract:
            return False
        try:
            tx = self.contract.functions.recordAlert(device_id).transact({
                "from": self.client.account,
                "gas": 100000,
            })
            self.client.w3.eth.wait_for_transaction_receipt(tx)
            return True
        except Exception as e:
            print(f"[ERROR] recordAlert failed: {e}")
            return False

    def _local_register(self, device_id: str, device_type: str):
        entries = []
        try:
            with open("device_registry.json", "r") as f:
                entries = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            pass
        entries.append({
            "device_id": device_id,
            "device_type": device_type,
            "status": "ACTIVE",
        })
        with open("device_registry.json", "w") as f:
            json.dump(entries, f, indent=2)
