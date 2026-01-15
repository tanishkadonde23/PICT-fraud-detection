from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from database import create_table, get_db_connection
from fraud_rules import calculate_risk
from ml_model import train_model, predict_anomaly   # ✅ ML IMPORT

app = Flask(__name__)
CORS(app)

# Create DB table
create_table()

@app.route("/")
def home():
    return "Trusta backend is running!"

@app.route("/app")
def app_page():
    return render_template("index.html")

# 🔥 USER TRANSACTION API
@app.route("/make_transaction", methods=["POST"])
def make_transaction():
    data = request.json

    # 1️⃣ Rule-based fraud risk
    risk_score, reasons = calculate_risk(data)

    # 2️⃣ ML-based anomaly risk
    ml_risk = predict_anomaly(data)
    if ml_risk > 0:
        risk_score += ml_risk
        reasons.append("ML detected anomalous behavior")

    # 3️⃣ Final decision
    if risk_score < 30:
        status = "ALLOWED"
    elif risk_score < 60:
        status = "WARNING"
    else:
        status = "BLOCKED"

    # 4️⃣ Save everything to database
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO transactions 
        (user_id, amount, transaction_type, location, device, new_device, timestamp, status, risk_score, reasons)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["user_id"],
        data["amount"],
        data["transaction_type"],
        data["location"],
        data["device"],
        data["new_device"],
        data["timestamp"],
        status,
        risk_score,
        ", ".join(reasons)
    ))

    conn.commit()
    conn.close()

    # 5️⃣ Retrain ML model with new data
    train_model()

    return jsonify({
        "status": status,
        "risk_score": risk_score,
        "reasons": reasons
    })

# 🔐 ADMIN DASHBOARD
@app.route("/admin")
def admin_dashboard():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM transactions ORDER BY id DESC")
    transactions = cursor.fetchall()

    conn.close()
    return render_template("admin.html", transactions=transactions)

if __name__ == "__main__":
    app.run(debug=True)
