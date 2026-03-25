from dataclasses import dataclass, field
from typing import Dict, Optional
from enum import Enum
import uuid
from datetime import datetime


class RiskLevel(Enum):
    LOW      = "LOW"
    MEDIUM   = "MEDIUM"
    HIGH     = "HIGH"
    CRITICAL = "CRITICAL"


@dataclass
class Transaction:
    user_id:           str
    amount:            float
    merchant:          str
    merchant_category: str
    country:           str
    device:            str
    ip_address:        str = "0.0.0.0"
    transaction_id:    str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    timestamp:         str = field(default_factory=lambda: datetime.utcnow().isoformat())
    fraud_score:       float = 0.0
    risk_level:        str = "LOW"
    action:            str = "ALLOW"

    def to_dict(self):
        return {
            "transaction_id":    self.transaction_id,
            "user_id":           self.user_id,
            "amount":            self.amount,
            "merchant":          self.merchant,
            "merchant_category": self.merchant_category,
            "country":           self.country,
            "device":            self.device,
            "ip_address":        self.ip_address,
            "timestamp":         self.timestamp,
            "fraud_score":       self.fraud_score,
            "risk_level":        self.risk_level,
            "action":            self.action,
        }


@dataclass
class FraudAlert:
    transaction_id: str
    user_id:        str
    fraud_score:    float
    risk_level:     str
    action:         str
    breakdown:      Dict[str, float]
    timestamp:      str
    amount:         float
    merchant:       str
    country:        str

    def to_dict(self):
        return {
            "transaction_id": self.transaction_id,
            "user_id":        self.user_id,
            "fraud_score":    self.fraud_score,
            "risk_level":     self.risk_level,
            "action":         self.action,
            "breakdown":      self.breakdown,
            "timestamp":      self.timestamp,
            "amount":         self.amount,
            "merchant":       self.merchant,
            "country":        self.country,
        }
