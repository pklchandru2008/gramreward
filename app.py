from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import date
from config import RATES, MIN_G, MAX_G, DAILY_LIMIT, DB_PATH

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/deposit")
def deposit_page():
    return render_template("deposit.html")

@app.route("/balance")
def balance_page():
    return render_template("balance.html")

@app.route("/dashboard")
def dashboard_page():
    return render_template("dashboard.html")

@app.route("/api/deposit", methods=["POST"])
def api_deposit():
    d = request.get_json()
    card = d.get("ration_card", "").strip()
    category = d.get("category", "")
    grams = float(d.get("grams", 0))

    conn = get_db()
    household = conn.execute(
        "SELECT * FROM households WHERE ration_card = ?", (card,)
    ).fetchone()
    if not household:
        return jsonify(status="REJECTED", reason="Card not enrolled"), 403

    if category not in RATES:
        return jsonify(status="REJECTED", reason="Unknown category"), 400

    if not (MIN_G[category] <= grams <= MAX_G[category]):
        status, reward, reason = "REJECTED", 0, "Weight out of range"
    else:
        today_count = conn.execute(
            "SELECT COUNT(*) FROM deposits WHERE ration_card = ? AND date(created_at) = ?",
            (card, date.today().isoformat()),
        ).fetchone()[0]
        if today_count >= DAILY_LIMIT:
            status, reward, reason = "REJECTED", 0, "Daily limit reached"
        else:
            reward = round(grams / 1000 * RATES[category], 2)
            status, reason = "ACCEPTED", ""

    conn.execute(
        "INSERT INTO deposits (ration_card, category, grams, reward, status) VALUES (?,?,?,?,?)",
        (card, category, grams, reward, status),
    )
    if status == "ACCEPTED":
        conn.execute(
            "UPDATE households SET points = points + ? WHERE ration_card = ?",
            (reward, card),
        )
    conn.commit()
    conn.close()
    return jsonify(status=status, reward=reward, reason=reason)

@app.route("/api/balance/<card>")
def api_balance(card):
    conn = get_db()
    row = conn.execute(
        "SELECT name, points FROM households WHERE ration_card = ?", (card,)
    ).fetchone()
    if not row:
        conn.close()
        return jsonify(error="Card not found"), 404
    history = conn.execute(
        "SELECT category, grams, reward, status, created_at FROM deposits "
        "WHERE ration_card = ? ORDER BY id DESC LIMIT 20", (card,)
    ).fetchall()
    conn.close()
    return jsonify(name=row["name"], points=row["points"],
                   history=[dict(h) for h in history])

@app.route("/api/dashboard")
def api_dashboard():
    conn = get_db()
    totals = conn.execute(
        "SELECT COUNT(*) AS deposits, COALESCE(SUM(grams),0) AS grams, "
        "COALESCE(SUM(reward),0) AS rewards FROM deposits WHERE status='ACCEPTED'"
    ).fetchone()
    by_cat = conn.execute(
        "SELECT category, COALESCE(SUM(grams),0) AS grams FROM deposits "
        "WHERE status='ACCEPTED' GROUP BY category"
    ).fetchall()
    conn.close()
    return jsonify(totals=dict(totals), by_category=[dict(r) for r in by_cat])

if __name__ == "__main__":
    app.run(debug=True)
