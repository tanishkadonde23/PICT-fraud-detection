import sqlite3

def get_db_connection():
    conn = sqlite3.connect("trusta.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            amount INTEGER,
            transaction_type TEXT,
            location TEXT,
            device TEXT,
            new_device TEXT,
            timestamp TEXT,
            status TEXT,
            risk_score INTEGER,
            reasons TEXT
        )
    """)

    conn.commit()
    conn.close()


def get_user_transactions(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM transactions WHERE user_id = ?",
        (user_id,)
    )

    rows = cursor.fetchall()
    conn.close()
    return rows
