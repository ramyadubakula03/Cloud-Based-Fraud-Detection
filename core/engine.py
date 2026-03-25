import math
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from core.models import Transaction, FraudAlert, RiskLevel


class FraudDetectionEngine:
    # Merchant category risk scores (0-1)
    MERCHANT_RISK = {
        "gambling": 0.9, "crypto": 0.85, "wire_transfer": 0.8,
        "electronics": 0.6, "travel": 0.5, "entertainment": 0.4,
        "grocery": 0.1, "utilities": 0.05, "healthcare": 0.1,
        "restaurant": 0.15, "retail": 0.2, "fuel": 0.15,
    }

    # High-risk countries
    HIGH_RISK_COUNTRIES = {"NG", "RU", "KP", "IR", "VE", "MM"}

    def __init__(self):
        self.user_profiles: Dict[str, dict] = {}
        self.alerts: List[FraudAlert] = []
        self.transactions: List[Transaction] = []
        self._seed_profiles()

    def _seed_profiles(self):
        """Seed user spending profiles for baseline."""
        users = [
            ("U001", 150.0, 45.0, "US", "Chrome/Windows"),
            ("U002", 800.0, 200.0, "UK", "Safari/iPhone"),
            ("U003", 300.0, 80.0, "IN", "Chrome/Android"),
            ("U004", 2000.0, 500.0, "SG", "Firefox/Mac"),
            ("U005", 50.0, 20.0, "CA", "Chrome/Windows"),
        ]
        for uid, avg, std, country, device in users:
            self.user_profiles[uid] = {
                "avg_amount": avg,
                "std_amount": std,
                "home_country": country,
                "usual_device": device,
                "txn_count": 0,
                "recent_txns": [],
                "total_spent": 0,
            }

    def _get_or_create_profile(self, user_id: str, amount: float, country: str, device: str) -> dict:
        if user_id not in self.user_profiles:
            self.user_profiles[user_id] = {
                "avg_amount": amount,
                "std_amount": amount * 0.3,
                "home_country": country,
                "usual_device": device,
                "txn_count": 0,
                "recent_txns": [],
                "total_spent": 0,
            }
        return self.user_profiles[user_id]

    def _amount_risk(self, amount: float, profile: dict) -> float:
        """Z-score based anomaly on transaction amount."""
        avg = profile["avg_amount"]
        std = max(profile["std_amount"], 1.0)
        z = abs(amount - avg) / std
        # sigmoid mapping
        risk = 1 / (1 + math.exp(-0.5 * (z - 3)))
        return min(risk, 1.0)

    def _velocity_risk(self, user_id: str, profile: dict) -> float:
        """Too many transactions in short time window."""
        now = datetime.utcnow()
        window = now - timedelta(hours=1)
        recent = [t for t in profile["recent_txns"] if t > window]
        count = len(recent)
        if count >= 10: return 0.95
        if count >= 5:  return 0.7
        if count >= 3:  return 0.4
        return 0.05

    def _location_risk(self, country: str, profile: dict) -> float:
        """Risk based on location mismatch and country risk."""
        risk = 0.0
        if country != profile["home_country"]:
            risk += 0.4
        if country in self.HIGH_RISK_COUNTRIES:
            risk += 0.5
        return min(risk, 1.0)

    def _time_risk(self) -> float:
        """Transactions at unusual hours are riskier."""
        hour = datetime.utcnow().hour
        if 2 <= hour <= 5:   return 0.6
        if 0 <= hour <= 1:   return 0.35
        if 22 <= hour <= 23: return 0.25
        return 0.05

    def _merchant_risk(self, category: str) -> float:
        return self.MERCHANT_RISK.get(category.lower(), 0.2)

    def _device_risk(self, device: str, profile: dict) -> float:
        if device != profile["usual_device"]:
            return 0.45
        return 0.02

    def score_transaction(self, txn: Transaction) -> dict:
        """
        Score a transaction across all risk dimensions.
        Returns weighted fraud score 0-1 and breakdown.
        """
        profile = self._get_or_create_profile(
            txn.user_id, txn.amount, txn.country, txn.device
        )

        scores = {
            "amount":   self._amount_risk(txn.amount, profile),
            "velocity": self._velocity_risk(txn.user_id, profile),
            "location": self._location_risk(txn.country, profile),
            "time":     self._time_risk(),
            "merchant": self._merchant_risk(txn.merchant_category),
            "device":   self._device_risk(txn.device, profile),
        }

        weights = {
            "amount": 0.30, "velocity": 0.25, "location": 0.20,
            "time": 0.10, "merchant": 0.10, "device": 0.05,
        }

        fraud_score = sum(scores[k] * weights[k] for k in scores)
        fraud_score = round(min(fraud_score, 1.0), 4)

        # Update profile
        profile["txn_count"] += 1
        profile["total_spent"] += txn.amount
        profile["recent_txns"].append(datetime.utcnow())
        # Update rolling average
        n = profile["txn_count"]
        old_avg = profile["avg_amount"]
        profile["avg_amount"] = ((old_avg * (n - 1)) + txn.amount) / n

        return {"fraud_score": fraud_score, "breakdown": scores}

    def analyze(self, txn: Transaction) -> FraudAlert:
        """Full analysis — score + classify + create alert."""
        result = self.score_transaction(txn)
        score = result["fraud_score"]

        if score >= 0.75:
            risk = RiskLevel.CRITICAL
            action = "BLOCK"
        elif score >= 0.55:
            risk = RiskLevel.HIGH
            action = "REVIEW"
        elif score >= 0.35:
            risk = RiskLevel.MEDIUM
            action = "MONITOR"
        else:
            risk = RiskLevel.LOW
            action = "ALLOW"

        txn.fraud_score = score
        txn.risk_level = risk.value
        txn.action = action

        alert = FraudAlert(
            transaction_id=txn.transaction_id,
            user_id=txn.user_id,
            fraud_score=score,
            risk_level=risk.value,
            action=action,
            breakdown=result["breakdown"],
            timestamp=datetime.utcnow().isoformat(),
            amount=txn.amount,
            merchant=txn.merchant,
            country=txn.country,
        )

        self.transactions.append(txn)
        if risk in (RiskLevel.HIGH, RiskLevel.CRITICAL):
            self.alerts.append(alert)

        return alert

    def get_stats(self) -> dict:
        txns = self.transactions
        if not txns:
            return {"total": 0, "flagged": 0, "blocked": 0, "flag_rate": 0,
                    "avg_score": 0, "total_volume": 0}
        flagged = [t for t in txns if t.fraud_score >= 0.55]
        blocked = [t for t in txns if t.action == "BLOCK"]
        return {
            "total": len(txns),
            "flagged": len(flagged),
            "blocked": len(blocked),
            "monitored": len([t for t in txns if t.action == "MONITOR"]),
            "allowed": len([t for t in txns if t.action == "ALLOW"]),
            "flag_rate": round(len(flagged) / len(txns) * 100, 1),
            "avg_score": round(sum(t.fraud_score for t in txns) / len(txns), 3),
            "total_volume": round(sum(t.amount for t in txns), 2),
        }
