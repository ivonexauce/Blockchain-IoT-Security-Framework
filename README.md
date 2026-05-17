# 🔗 Blockchain-IoT-Security-Framework

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Solidity](https://img.shields.io/badge/Solidity-0.8.x-purple.svg)
![Docker](https://img.shields.io/badge/Docker-Compose-blue.svg)
![Status](https://img.shields.io/badge/Status-Active-green.svg)

> **Zero-Trust IoT Architecture with On-Chain Audit Trail, Federated AI Anomaly Detection, and Blockchain-Based Device Identity Management**

Built by **UMBA YANGA IVON EXAUCE** — Deep-Tech Systems Architect & Innovation Strategist | UMBA Consulting Engineers

---

## 🎯 Overview

This framework addresses one of the most critical challenges in modern enterprise IoT deployments: **securing device communication, detecting anomalies in real time, and maintaining tamper-proof audit trails** — all without relying on a centralized trust authority.

It combines:
- **MQTT-based IoT device simulation** with TLS encryption
- **AI-powered anomaly detection** at the edge and cloud layers
- **Blockchain-based device identity & access management** (Ethereum testnet)
- **Federated learning** for privacy-preserving model training across distributed IoT nodes
- **Smart contract audit logging** for immutable event records

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    BLOCKCHAIN LAYER (Ethereum/Hardhat)           │
│         Device Registry Contract │ Audit Log Contract            │
└───────────────────────┬─────────────────────────────────────────┘
                        │ Web3.py
┌───────────────────────▼─────────────────────────────────────────┐
│                  AI ANOMALY DETECTION ENGINE                      │
│     Isolation Forest │ LSTM Autoencoder │ Federated Aggregator    │
└──────────┬────────────────────────────────────────┬─────────────┘
           │                                        │
┌──────────▼──────────┐                  ┌──────────▼──────────────┐
│   MQTT BROKER        │                  │   DASHBOARD (Streamlit)  │
│   (Mosquitto + TLS)  │                  │   Real-time alerts &     │
│                      │                  │   blockchain explorer    │
└──────────┬──────────┘                  └─────────────────────────┘
           │
┌──────────▼──────────────────────────────────────────────────────┐
│                    IoT DEVICE SIMULATORS                          │
│  Temperature Sensor │ Smart Meter │ Industrial PLC │ CCTV Node    │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
Blockchain-IoT-Security-Framework/
│
├── mqtt_broker/
│   ├── broker_config.py          # Mosquitto TLS configuration
│   ├── subscriber.py             # Alert subscriber & forwarder
│   └── mosquitto.conf            # MQTT broker config file
│
├── iot_simulator/
│   ├── device_factory.py         # Generates virtual IoT devices
│   ├── temperature_sensor.py     # Temperature anomaly simulator
│   ├── smart_meter.py            # Energy usage simulator
│   ├── industrial_plc.py         # PLC command injection simulator
│   └── payload_generator.py      # Realistic MQTT payload builder
│
├── ai_anomaly/
│   ├── isolation_forest.py       # Unsupervised anomaly detection
│   ├── lstm_autoencoder.py       # Deep learning time-series detector
│   ├── federated_aggregator.py   # Federated learning coordinator
│   ├── local_trainer.py          # Edge node local model trainer
│   └── feature_extractor.py      # IoT feature engineering pipeline
│
├── blockchain/
│   ├── deploy.py                 # Contract deployment script (Web3.py)
│   ├── device_registry.py        # On-chain device identity manager
│   ├── audit_logger.py           # Immutable alert logger to chain
│   └── web3_client.py            # Ethereum RPC client wrapper
│
├── contracts/
│   ├── DeviceRegistry.sol        # Device identity & access control
│   └── AuditLog.sol              # Immutable event audit contract
│
├── dashboard/
│   ├── app.py                    # Streamlit SOC dashboard
│   ├── blockchain_explorer.py    # Live on-chain event viewer
│   └── alert_visualizer.py      # Real-time threat map
│
├── tests/
│   ├── test_anomaly.py           # Unit tests for AI models
│   ├── test_blockchain.py        # Contract interaction tests
│   └── test_mqtt.py              # Broker connectivity tests
│
├── docs/
│   └── architecture.md           # Detailed system design doc
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
└── README.md
```

---

## ⚙️ Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.10+
- Node.js (for Hardhat)

### Run with Docker

```bash
git clone https://github.com/ivonexauce/Blockchain-IoT-Security-Framework.git
cd Blockchain-IoT-Security-Framework
cp .env.example .env
docker-compose up --build
```

### Manual Setup

```bash
pip install -r requirements.txt

# Start local Ethereum node
npx hardhat node

# Deploy contracts
python blockchain/deploy.py

# Start MQTT broker
python mqtt_broker/broker_config.py

# Launch IoT simulators
python iot_simulator/device_factory.py

# Start AI engine
python ai_anomaly/isolation_forest.py

# Open dashboard
streamlit run dashboard/app.py
```

---

## 🔐 Smart Contracts

### `DeviceRegistry.sol`
Manages device identity, registration, and access control on-chain. Every IoT device must be registered before it can publish data. Unauthorized devices are flagged and their events are rejected.

### `AuditLog.sol`
Logs critical security events (anomalies, unauthorized access, threshold breaches) immutably on the Ethereum testnet. Events include device ID, timestamp, threat level, and hash of the payload.

---

## 🧠 AI Models

| Model | Type | Use Case |
|---|---|---|
| Isolation Forest | Unsupervised | General-purpose outlier detection |
| LSTM Autoencoder | Deep Learning | Time-series anomaly in sensor streams |
| Federated Aggregator | Distributed ML | Privacy-preserving cross-node training |

---

## 🌐 Federated Learning Flow

```
Edge Node 1 ──► Local Train ──► Send Gradients ──┐
Edge Node 2 ──► Local Train ──► Send Gradients ──┼──► Global Aggregator ──► Updated Model
Edge Node 3 ──► Local Train ──► Send Gradients ──┘         │
                                                         Distribute back
```

No raw data leaves the edge — only model updates are shared, preserving data privacy across enterprise IoT deployments.

---

## 📊 Dashboard Features

- Live MQTT message stream
- Real-time anomaly alerts with severity scoring
- Blockchain event explorer (on-chain audit trail viewer)
- Device health map
- Threat frequency heatmap by device type

---

## 🔬 Research Applications

This framework is designed to support academic research in:
- IoT Security Architecture
- Blockchain-based Trust Management
- Federated Learning for Edge AI
- Zero-Trust Network Design

*Connected to ongoing PhD research at UMBA Consulting Engineers in Blockchain-secured IoT for Sustainable Enterprise Applications.*

---

## 📜 License
MIT License — free to use, distribute, and modify.

---

## 🙌 Author

**UMBA YANGA IVON EXAUCE (Ebb)**  
Deep-Tech Systems Architect & Innovation Strategist  
Founder & CEO — UMBA Consulting Engineers | President, Congolese Community of Bangalore

🎓 AI • Blockchain Security • Computational Nanoscience • IoT • Smart Enterprise Systems  
🌐 [umbaconsulting.com](https://umbaconsulting.com) | 📧 umbayanga6bio@gmail.com

> *"The future belongs to intelligent, secure, and sustainable systems built with vision, innovation, and trust."*
