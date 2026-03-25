import random
import uuid
from datetime import datetime
from core.models import Transaction

MERCHANTS = [
    ("Amazon", "retail"), ("Netflix", "entertainment"), ("Shell", "fuel"),
    ("Walmart", "grocery"), ("Delta Airlines", "travel"), ("Apple Store", "electronics"),
    ("Lucky Casino", "gambling"), ("CryptoExchange", "crypto"), ("McDonald's", "restaurant"),
    ("CVS Pharmacy", "healthcare"), ("Uber", "travel"), ("Best Buy", "electronics"),
    ("Western Union", "wire_transfer"), ("Whole Foods", "grocery"), ("Steam", "entertainment"),
]

DEVICES = [
    "Chrome/Windows", "Safari/iPhone", "Chrome/Android",
    "Firefox/Mac", "Edge/Windows", "Unknown/Unknown",
]

COUNTRIES = ["US", "UK", "IN", "SG", "CA", "AU", "DE", "FR", "NG", "RU", "BR", "JP"]

USERS = ["U001", "U002", "U003", "U004", "U005"]


def generate_normal_transaction(user_id: str = None) -> Transaction:
    """Generate a normal, low-risk transaction."""
    uid = user_id or random.choice(USERS)
    merchant, category = random.choice([
        m for m in MERCHANTS if m[1] not in ("gambling", "crypto", "wire_transfer")
    ])
    return Transaction(
        user_id=uid,
        amount=round(random.uniform(5, 500), 2),
        merchant=merchant,
        merchant_category=category,
        country=random.choice(["US", "UK", "CA", "AU", "DE"]),
        device=random.choice(["Chrome/Windows", "Safari/iPhone", "Chrome/Android"]),
        ip_address=f"192.168.{random.randint(1,254)}.{random.randint(1,254)}",
    )


def generate_fraudulent_transaction(fraud_type: str = None) -> Transaction:
    """Generate a suspicious/fraudulent transaction."""
    uid = random.choice(USERS)
    fraud_types = fraud_type or random.choice([
        "high_amount", "high_risk_merchant", "foreign_location",
        "unusual_device", "velocity"
    ])

    if fraud_types == "high_amount":
        merchant, category = random.choice([m for m in MERCHANTS if m[1] == "electronics"])
        return Transaction(
            user_id=uid, amount=round(random.uniform(3000, 15000), 2),
            merchant=merchant, merchant_category=category,
            country="US", device="Chrome/Windows",
            ip_address=f"10.0.{random.randint(1,254)}.{random.randint(1,254)}",
        )
    elif fraud_types == "high_risk_merchant":
        merchant, category = random.choice([
            m for m in MERCHANTS if m[1] in ("gambling", "crypto", "wire_transfer")
        ])
        return Transaction(
            user_id=uid, amount=round(random.uniform(500, 5000), 2),
            merchant=merchant, merchant_category=category,
            country="US", device="Chrome/Windows",
            ip_address=f"172.16.{random.randint(1,254)}.{random.randint(1,254)}",
        )
    elif fraud_types == "foreign_location":
        merchant, category = random.choice(MERCHANTS)
        return Transaction(
            user_id=uid, amount=round(random.uniform(100, 2000), 2),
            merchant=merchant, merchant_category=category,
            country=random.choice(["NG", "RU", "KP", "IR"]),
            device="Chrome/Windows",
            ip_address=f"41.{random.randint(1,254)}.{random.randint(1,254)}.{random.randint(1,254)}",
        )
    elif fraud_types == "unusual_device":
        merchant, category = random.choice(MERCHANTS)
        return Transaction(
            user_id=uid, amount=round(random.uniform(200, 3000), 2),
            merchant=merchant, merchant_category=category,
            country="US", device="Unknown/Unknown",
            ip_address=f"85.{random.randint(1,254)}.{random.randint(1,254)}.{random.randint(1,254)}",
        )
    else:
        merchant, category = random.choice(MERCHANTS)
        return Transaction(
            user_id=uid, amount=round(random.uniform(50, 500), 2),
            merchant=merchant, merchant_category=category,
            country="US", device="Chrome/Windows",
            ip_address=f"192.168.{random.randint(1,254)}.{random.randint(1,254)}",
        )


def generate_batch(count: int = 20) -> list:
    """Generate a mixed batch of transactions (80% normal, 20% fraudulent)."""
    txns = []
    for _ in range(count):
        if random.random() < 0.2:
            txns.append(generate_fraudulent_transaction())
        else:
            txns.append(generate_normal_transaction())
    return txns
