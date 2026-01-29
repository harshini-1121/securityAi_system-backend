from flask import Flask, request, jsonify
import sqlite3
from analyzer import analyze_uploaded_dataset
import os

app = Flask(__name__)

DB_NAME = "database.db"
DATASET_FILE = "uploaded_logs.csv"

# ---------- Initialize Database ----------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS rules(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            rule TEXT,
            reason TEXT,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------- Root Test ----------
@app.route("/")
def home():
    return jsonify({"status": "SecurityPolicyAI Backend Running"})

# ---------- Upload Dataset ----------
@app.route("/upload_dataset", methods=["POST"])
def upload_dataset():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
    
    file = request.files['file']
    file.save(DATASET_FILE)

    return jsonify({"status": "Dataset uploaded successfully"})

# ---------- Start Analysis ----------
@app.route("/start_analysis", methods=["POST"])
def start_analysis():
    if not os.path.exists(DATASET_FILE):
        return jsonify({"error": "Dataset not uploaded"}), 400

    analyze_uploaded_dataset(DATASET_FILE)
    return jsonify({"status": "Analysis complete"})

# ---------- Get Live Rules ----------
@app.route("/live_rules", methods=["GET"])
def live_rules():
    conn = sqlite3.connect(DB_NAME)
    rules = conn.execute("SELECT * FROM rules").fetchall()
    conn.close()
    return jsonify(rules)

# ---------- Approve Rule ----------
@app.route("/approve/<int:rule_id>", methods=["GET"])
def approve_rule(rule_id):
    conn = sqlite3.connect(DB_NAME)
    conn.execute("UPDATE rules SET status='Active' WHERE id=?", (rule_id,))
    conn.commit()
    conn.close()
    return jsonify({"status": "Rule approved"})

# ---------- Run Server ----------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)