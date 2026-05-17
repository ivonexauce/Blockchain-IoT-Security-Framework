"""
test_mqtt.py — Broker connectivity and payload tests
"""

import sys
import os
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from iot_simulator.device_factory import (
    generate_device_id, generate_temperature_payload,
    generate_smart_meter_payload, generate_plc_payload,
    generate_cctv_payload, PAYLOAD_GENERATORS,
)
from iot_simulator.temperature_sensor import generate_reading as temp_gen
from iot_simulator.smart_meter import generate_reading as meter_gen
from iot_simulator.industrial_plc import generate_reading as plc_gen
from iot_simulator.payload_generator import build_payload, parse_payload


class TestPayloadGeneration:
    def test_generate_device_id(self):
        assert generate_device_id("TEMP", 1) == "TEMP-0001"
        assert generate_device_id("PLC", 100) == "PLC-0100"

    def test_temperature_payload_fields(self):
        payload = generate_temperature_payload("TEMP-0001")
        assert payload["device_id"] == "TEMP-0001"
        assert payload["type"] == "temperature_sensor"
        assert "temperature_c" in payload
        assert "anomaly_injected" in payload

    def test_smart_meter_payload_fields(self):
        payload = generate_smart_meter_payload("METER-0001")
        assert payload["type"] == "smart_meter"
        assert "energy_kwh" in payload

    def test_plc_payload_fields(self):
        payload = generate_plc_payload("PLC-0001")
        assert payload["type"] == "industrial_plc"
        assert "command" in payload

    def test_cctv_payload_fields(self):
        payload = generate_cctv_payload("CCTV-0001")
        assert payload["type"] == "cctv_node"
        assert "bandwidth_mbps" in payload

    def test_payload_generators_map(self):
        assert "temperature_sensor" in PAYLOAD_GENERATORS
        assert "smart_meter" in PAYLOAD_GENERATORS

    def test_temperature_simulator_module(self):
        raw = temp_gen("TEMP-0001")
        payload = json.loads(raw)
        assert payload["device_id"] == "TEMP-0001"
        assert payload["type"] == "temperature_sensor"

    def test_smart_meter_simulator_module(self):
        raw = meter_gen("METER-0001")
        payload = json.loads(raw)
        assert payload["type"] == "smart_meter"

    def test_plc_simulator_module(self):
        raw = plc_gen("PLC-0001")
        payload = json.loads(raw)
        assert payload["type"] == "industrial_plc"

    def test_build_and_parse_payload(self):
        raw = build_payload("TEST-0001", "test_device", {"value": 42})
        parsed = parse_payload(raw)
        assert parsed["device_id"] == "TEST-0001"
        assert parsed["value"] == 42
