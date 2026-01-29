import pandas as pd
import sqlite3

DB_NAME = "database.db"

def analyze_uploaded_dataset(csv_file):
    df = pd.read_csv(csv_file)

    # Clear old rules
    conn = sqlite3.connect(DB_NAME)
    conn.execute("DELETE FROM rules")
    conn.commit()
    conn.close()

    # ---- Simple AI-style Analysis ----
    # Count attack categories
    if "attack_cat" not in df.columns:
        return
    
    attack_counts = df["attack_cat"].value_counts()

    suggestions = []

    for attack, count in attack_counts.items():
        if attack != "Normal" and count > 50:
            rule = f"Block traffic related to {attack} attacks"
            reason = f"Detected {count} {attack} attack patterns in logs"
            suggestions.append((rule, reason, "Suggested"))

    # If no attacks found, add default safe rule
    if not suggestions:
        suggestions.append((
            "No malicious activity detected",
            "Dataset shows normal traffic patterns",
            "Suggested"
        ))

    # Save suggestions to DB
    conn = sqlite3.connect(DB_NAME)
    for rule, reason, status in suggestions:
        conn.execute(
            "INSERT INTO rules(rule,reason,status) VALUES (?,?,?)",
            (rule, reason, status)
        )
    conn.commit()
    conn.close()