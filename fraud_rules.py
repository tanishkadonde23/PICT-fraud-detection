from datetime import datetime
from database import get_user_transactions

def calculate_risk(transaction):
    risk_score = 0
    reasons = []

    user_id = transaction["user_id"]
    amount = int(transaction["amount"])
    location = transaction["location"]
    device = transaction["device"]
    tx_type = transaction["transaction_type"]
    new_device = transaction["new_device"]
    timestamp = transaction["timestamp"]

    # ---------------- BASIC RULES ----------------

    if amount > 50000:
        risk_score += 20
        reasons.append("High transaction amount")

    if new_device == "yes":
        risk_score += 15
        reasons.append("New device detected")

    hour = datetime.fromisoformat(timestamp).hour
    if 0 <= hour <= 5:
        risk_score += 10
        reasons.append("Unusual transaction time")

    if tx_type == "transfer":
        risk_score += 10
        reasons.append("Risky transaction type")

    # ---------------- HISTORY RULES ----------------

    history = get_user_transactions(user_id)
    print("DEBUG → history count:", len(history))

    if len(history) >= 1:
        avg_amount = sum([row["amount"] for row in history]) / len(history)

        if amount > 3 * avg_amount:
            risk_score += 25
            reasons.append("Amount much higher than user's average")

        past_locations = set(row["location"] for row in history)
        if location not in past_locations:
            risk_score += 15
            reasons.append("New location for this user")

        past_devices = set(row["device"] for row in history)
        if device not in past_devices:
            risk_score += 15
            reasons.append("New device for this user")

    # ---------------- FREQUENCY RULE ----------------

    recent_tx_count = 0
    now = datetime.fromisoformat(timestamp)

    for row in history:
        past_time = datetime.fromisoformat(row["timestamp"])
        if (now - past_time).seconds <= 300:
            recent_tx_count += 1

    if recent_tx_count >= 3:
        risk_score += 20
        reasons.append("Too many transactions in short time")

    return risk_score, reasons
