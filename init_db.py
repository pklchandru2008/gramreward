import sqlite3
import os

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "waste.db")
SCHEMA = os.path.join(BASE, "..", "schema.sql")

conn = sqlite3.connect(DB)
with open(SCHEMA) as f:
    conn.executescript(f.read())
conn.executemany(
    "INSERT OR IGNORE INTO households (ration_card, name, mobile, ward) VALUES (?,?,?,?)",
    [
        ("RC-1001", "Lakshmi", "9000000001", "Ward 1"),
        ("RC-1002", "Murugan", "9000000002", "Ward 2"),
    ],
)
conn.commit()
conn.close()
print("Database ready:", DB)
