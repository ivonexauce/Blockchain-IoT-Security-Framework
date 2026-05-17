"""
test_blockchain.py — Contract interaction tests
"""

import sys
import os
import json
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from blockchain.audit_logger import BlockchainAuditLogger, SEVERITY_MAP
from blockchain.web3_client import Web3Client
from blockchain.device_registry import DeviceRegistry


class TestAuditLogger:
    def setup_method(self):
        self.logger = BlockchainAuditLogger()
        self.test_payload = {"device_id": "TEMP-0001", "temperature_c": 87.5}

    def test_severity_map(self):
        assert SEVERITY_MAP["LOW"] == 0
        assert SEVERITY_MAP["HIGH"] == 2
        assert SEVERITY_MAP["CRITICAL"] == 3

    def test_hash_payload(self):
        h = self.logger.hash_payload(self.test_payload)
        assert len(h) == 32
        assert isinstance(h, bytes)

    def test_fallback_logging(self):
        self.logger._local_fallback("TEMP-0001", "HIGH", "SPIKE", self.test_payload, -0.35)
        with open("audit_fallback.jsonl") as f:
            entry = json.loads(f.read().strip())
        assert entry["device_id"] == "TEMP-0001"
        assert entry["severity"] == "HIGH"
        os.remove("audit_fallback.jsonl")

    def test_get_total_events_no_contract(self):
        assert self.logger.get_total_events() == 0

    def test_get_event_no_contract(self):
        assert self.logger.get_event(1) is None


class TestWeb3Client:
    def test_singleton(self):
        c1 = Web3Client()
        c2 = Web3Client()
        assert c1 is c2

    def test_is_connected_false(self):
        client = Web3Client()
        assert client.is_connected is False

    def test_account_none(self):
        client = Web3Client()
        assert client.account is None


class TestDeviceRegistry:
    def test_init_no_contract(self):
        registry = DeviceRegistry()
        assert registry.contract is None
