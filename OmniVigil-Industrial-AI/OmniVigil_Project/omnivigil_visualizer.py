import sqlite3
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

DB_PATH = Path(__file__).parent / 'omnivigil_factory.db'

# 1. Data uthana
conn = sqlite3.connect(DB_PATH)
df = pd.read_sql_query("SELECT * FROM telemetry", conn)
conn.close()

# 2. Graph ki setting
plt.figure(figsize=(10, 5)) # Graph ka size (Width, Height)

# 3. Temperature ki line draw karna
plt.plot(df['id'], df['temp'], color='red', label='Machine Temperature')

# 4. Sajaawat (Titles and Labels)
plt.title('OmniVigil Live: Machine Temperature Over Time')
plt.xlabel('Reading Number (Time)')
plt.ylabel('Temperature (Celsius)')
plt.legend() # Label dikhane ke liye
plt.grid(True) # Peeche boxes dikhane ke liye

# 5. Graph ko screen par dikhana
print("Graph is Generating.....")
plt.show()