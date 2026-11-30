import sqlite3
import sys
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

DB_PATH = Path(__file__).parent / 'omnivigil_factory.db'

# 1. Database file banana
connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

# 2. Machine ki health (Telemetry) ke liye table banana
cursor.execute('''
CREATE TABLE IF NOT EXISTS telemetry (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    temp REAL,
    vibration REAL,
    machine_status TEXT
)
''')

print(f"OmniVigil Database successfully verified at: {DB_PATH}")

connection.commit()
connection.close()