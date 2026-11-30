import sqlite3
import sys
from pathlib import Path
import pandas as pd

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

DB_PATH = Path(__file__).parent / 'omnivigil_factory.db'

# 1. Database se connect karna
conn = sqlite3.connect(DB_PATH)

# 2. SQL ka saara data uthakar Pandas 'DataFrame' mein daalna
df = pd.read_sql_query("SELECT * FROM telemetry", conn)

# 3. Connection band karna
conn.close()

# 4. Data ka "Analysis" karna (The Magic Part)
print("--- OmniVigil Data Report ---")
print(f"Total Records found: {len(df)}") # Kitne baar data save hua

# Max aur Average nikalna
max_temp = df['temp'].max()
avg_vib = df['vibration'].mean()

print(f"Maximum Temperature: {max_temp} C")
print(f"Average Vibration: {avg_vib:.2f} mm/s")

# 5. Sirf wo data dikhana jahan temperature 70 se upar gaya (Danger Zone)
danger_zone = df[df['temp'] > 70]
print("\n--- Danger Zone (Temp > 70C) ---")
print(danger_zone)