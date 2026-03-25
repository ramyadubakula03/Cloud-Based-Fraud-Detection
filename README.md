# FraudShield — Cloud-Based Fraud Detection System

Real-time transaction fraud detection engine inspired by **Azure Stream Analytics + Azure ML**.

## Features

| Feature | Description |
|---|---|
| **Multi-factor scoring** | 6 risk dimensions: amount, velocity, location, time, merchant, device |
| **Real-time analysis** | Sub-millisecond scoring per transaction |
| **User profiling** | Rolling baseline per user (avg spend, home country, usual device) |
| **Velocity checks** | Detects too many transactions in short time windows |
| **Anomaly detection** | Z-score based amount anomaly detection |
| **Risk classification** | LOW / MEDIUM / HIGH / CRITICAL with actions: ALLOW / MONITOR / REVIEW / BLOCK |
| **Live dashboard** | Real-time transaction feed + fraud alerts + stats |
| **Transaction simulator** | Generate normal and fraudulent transactions for testing |
| **Custom analysis** | Analyze any transaction via REST API or dashboard form |

## Project Structure

```
fraud_detection/
├── app.py              # Flask API + Dashboard
├── requirements.txt
└── core/
    ├── engine.py       # Fraud scoring engine (6 risk factors)
    ├── models.py       # Transaction, FraudAlert, RiskLevel models
    └── simulator.py    # Transaction generator for testing
```

## Quick Start

```bash
pip install flask
python app.py
# Visit http://localhost:5004
```

## Fraud Scoring Logic

```
fraud_score = (
  amount_risk   × 0.30  +   # Z-score vs user history
  velocity_risk × 0.25  +   # Txns per hour
  location_risk × 0.20  +   # Country mismatch / high-risk country
  time_risk     × 0.10  +   # Late night transactions
  merchant_risk × 0.10  +   # Gambling, crypto, wire transfer
  device_risk   × 0.05      # Unknown/mismatched device
)
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/stats` | System-wide stats |
| GET | `/api/transactions` | Recent transactions |
| GET | `/api/alerts` | Fraud alerts (HIGH + CRITICAL) |
| POST | `/api/analyze` | Analyze a custom transaction |
| POST | `/api/simulate` | Simulate normal/fraud transactions |

## Resume Bullets

- Built a real-time fraud detection engine scoring transactions across 6 risk dimensions (amount anomaly, velocity, geo-location, time, merchant category, device fingerprint) with sub-millisecond latency
- Implemented statistical anomaly detection using z-score analysis on per-user spending baselines with exponential moving average updates
- Designed a weighted multi-factor fraud scoring model producing risk classifications (LOW/MEDIUM/HIGH/CRITICAL) and automated actions (ALLOW/MONITOR/REVIEW/BLOCK)
- Built a live monitoring dashboard with real-time transaction feeds, fraud alert breakdowns, and an interactive transaction simulator

## Tech Stack
Python 3, Flask — No ML libraries needed (pure statistical scoring)
Production path: Azure Stream Analytics, Azure ML, Azure Event Hubs, Azure Cosmos DB
