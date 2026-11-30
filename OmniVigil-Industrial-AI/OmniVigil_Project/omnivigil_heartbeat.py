import sqlite3
import random
import time
from pathlib import Path

DB_PATH = Path(__file__).parent / 'omnivigil_factory.db'

def start_machine():
    print("OmniVigil Heartbeat: Started! (Press Ctrl+C to stop)")
    
    while True:
        # 1. Fake Sensor Data generate karna
        temp = round(random.uniform(40.0, 80.0), 2)
        vibration = round(random.uniform(0.1, 5.5), 2)
        status = "CRITICAL: OVERHEATING" if temp > 75 else "System Healthy"
        
        # 2. Database se connect karna
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # 3. Data ko table mein save karna (including status)
        cursor.execute("INSERT INTO telemetry (temp, vibration, machine_status) VALUES (?, ?, ?)", 
                       (temp, vibration, status))
        
        # 4. Save karke connection band karna
        conn.commit()
        conn.close()
        
        print(f"Data Synced -> Temp: {temp}C, Vib: {vibration}mm/s, Status: {status}")
        
        # 5. 2 second break
        time.sleep(2)

if __name__ == "__main__":
    start_machine()