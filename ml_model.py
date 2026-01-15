import numpy as np
from sklearn.ensemble import IsolationForest
from database import get_db_connection

model = None

def train_model():
    global model

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT amount, new_device, transaction_type, timestamp
        FROM transactions
    """)
    rows = cursor.fetchall()
    conn.close()

    if len(rows) < 10:
        return None   # not enough data yet

    data = []

    for row in rows:
        amount = row["amount"]
        new_device = 1 if row["new_device"] == "yes" else 0
        tx_type = 1 if row["transaction_type"] == "transfer" else 0
        hour = int(row["timestamp"][11:13])

        data.append([amount, new_device, tx_type, hour])

    X = np.array(data)

    model = IsolationForest(
        contamination=0.1,
        random_state=42
    )
    model.fit(X)

    return model


def predict_anomaly(transaction):
    global model

    if model is None:
        return 0   # no ML risk yet

    amount = int(transaction["amount"])
    new_device = 1 if transaction["new_device"] == "yes" else 0
    tx_type = 1 if transaction["transaction_type"] == "transfer" else 0
    hour = int(transaction["timestamp"][11:13])

    X = np.array([[amount, new_device, tx_type, hour]])

    prediction = model.predict(X)  # -1 = anomaly, 1 = normal

    if prediction[0] == -1:
        return 25   # ML adds risk
    return 0
