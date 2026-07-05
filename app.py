"""
ParkHive Operator Dashboard — Backend API

A full-stack CRUD service that lets parking-lot operators register their lot and
toggle real-time slot availability. This is the "Operator Network" the WhatsApp bot
(project 01) queries in real time.

Run:
    pip install -r requirements.txt
    python app.py
Then open frontend/index.html in a browser (it calls this API on localhost:5001).
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "operators.db")

app = Flask(__name__)
CORS(app)


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS lots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            zone TEXT NOT NULL,
            total_slots INTEGER NOT NULL,
            available_slots INTEGER NOT NULL,
            price_per_hour INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/api/lots", methods=["GET"])
def list_lots():
    zone = request.args.get("zone")
    conn = get_db()
    if zone:
        rows = conn.execute("SELECT * FROM lots WHERE zone = ?", (zone,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM lots").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/lots", methods=["POST"])
def create_lot():
    data = request.get_json(force=True)
    required = ["name", "zone", "total_slots", "price_per_hour"]
    missing = [f for f in required if f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {missing}"}), 400

    conn = get_db()
    cur = conn.execute(
        "INSERT INTO lots (name, zone, total_slots, available_slots, price_per_hour) "
        "VALUES (?, ?, ?, ?, ?)",
        (data["name"], data["zone"], data["total_slots"], data["total_slots"], data["price_per_hour"]),
    )
    conn.commit()
    lot_id = cur.lastrowid
    conn.close()
    return jsonify({"id": lot_id, "message": "Lot registered"}), 201


@app.route("/api/lots/<int:lot_id>/availability", methods=["PATCH"])
def update_availability(lot_id):
    data = request.get_json(force=True)
    if "available_slots" not in data:
        return jsonify({"error": "available_slots required"}), 400

    conn = get_db()
    lot = conn.execute("SELECT * FROM lots WHERE id = ?", (lot_id,)).fetchone()
    if not lot:
        conn.close()
        return jsonify({"error": "Lot not found"}), 404

    new_avail = max(0, min(lot["total_slots"], int(data["available_slots"])))
    conn.execute("UPDATE lots SET available_slots = ? WHERE id = ?", (new_avail, lot_id))
    conn.commit()
    conn.close()
    return jsonify({"id": lot_id, "available_slots": new_avail})


@app.route("/api/lots/<int:lot_id>", methods=["DELETE"])
def delete_lot(lot_id):
    conn = get_db()
    conn.execute("DELETE FROM lots WHERE id = ?", (lot_id,))
    conn.commit()
    conn.close()
    return jsonify({"message": "deleted"})


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5001)
