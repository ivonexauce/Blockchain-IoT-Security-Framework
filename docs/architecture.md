# Architecture — Blockchain-IoT Security Framework

## System Overview

A zero-trust IoT architecture combining MQTT telemetry, AI-powered anomaly detection (Isolation Forest + LSTM Autoencoder), federated learning, and an Ethereum-based on-chain audit trail.

## Layers

### 1. IoT Device Layer (`iot_simulator/`)
Simulates temperature sensors, smart meters, industrial PLCs, and CCTV nodes. Each device publishes to an MQTT topic using the `device_factory.py` orchestrator or individual simulator modules. Payloads include injected anomalies for testing.

### 2. Communication Layer (`mqtt_broker/`)
Eclipse Mosquitto MQTT broker with TLS encryption. The subscriber listens for anomaly events on `iot/anomalies/#` and forwards them to the blockchain logger.

### 3. AI Detection Layer (`ai_anomaly/`)
- **Isolation Forest** — Unsupervised outlier detection on numeric IoT features
- **LSTM Autoencoder** — Time-series reconstruction error detection (falls back to mock mode without PyTorch)
- **Federated Aggregator** — Coordinates privacy-preserving model training across edge nodes
- **Local Trainer** — Edge-side model checkpointing

### 4. Blockchain Layer (`blockchain/`, `contracts/`)
- **DeviceRegistry.sol** — On-chain device identity and access control
- **AuditLog.sol** — Immutable event logging for security alerts
- Deployed via `deploy.py` to a local Hardhat node

### 5. Dashboard Layer (`dashboard/`)
Streamlit-based SOC dashboard with live event stream, blockchain explorer, and alert analytics.

## Data Flow

```
IoT Device → MQTT Broker → AI Detector → Alert → Blockchain Audit Log
                                                  → Dashboard (Streamlit)
```

## Deployment

See `README.md` for Docker Compose and manual setup instructions.
