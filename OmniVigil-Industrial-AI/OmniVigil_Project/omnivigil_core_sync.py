import cv2
import sqlite3
import random
import time
import sys
import numpy as np
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

DB_PATH = Path(__file__).parent / 'omnivigil_factory.db'
CONTROL_PATH = Path(__file__).parent / 'machine_control.txt'
LATEST_FRAME_PATH = Path(__file__).parent / 'latest_frame.jpg'

def generate_synthetic_frame(iteration):
    """Generates a synthetic industrial camera inspection frame if hardware camera is unavailable."""
    frame = np.full((480, 640, 3), 40, dtype=np.uint8)
    # Draw conveyor / metal workpiece
    cv2.rectangle(frame, (80, 60), (560, 420), (120, 120, 120), -1)
    cv2.rectangle(frame, (100, 80), (540, 400), (90, 95, 100), -1)
    
    # Text marking
    cv2.putText(frame, "OMNIVIGIL CONVEYOR LINE 1", (110, 120), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
    
    # Inject simulated surface crack periodically
    has_defect = (iteration % 8 == 0)
    if has_defect:
        pts = np.array([[220, 180], [280, 240], [310, 220], [390, 310], [420, 290]], np.int32)
        cv2.polylines(frame, [pts], False, (20, 20, 20), 4)
        cv2.putText(frame, "! SURFACE CRACK DETECTED !", (160, 360), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
    else:
        # Normal texture
        cv2.line(frame, (120, 250), (520, 250), (105, 105, 105), 1)
        
    return frame, has_defect

def start_omnivigil_sync(show_gui=False):
    print("--- OmniVigil: Industrial Edge AI Core System Starting ---", flush=True)
    
    # 1. Camera check (try DirectShow on Windows for instant capture)
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW) if sys.platform.startswith('win') else cv2.VideoCapture(0)
    if not cap.isOpened():
        cap = cv2.VideoCapture(0)
        
    has_camera = False
    if cap.isOpened():
        ret, test_frame = cap.read()
        if ret and test_frame is not None:
            has_camera = True
            print("[OmniVigil Vision] Hardware camera detected and online.", flush=True)
    
    if not has_camera:
        print("[OmniVigil Vision] Hardware camera not detected. Running with simulated edge inspection stream.", flush=True)
    
    iteration = 0
    try:
        while True:
            iteration += 1
            
            # 1. Frame acquisition
            if has_camera:
                ret, frame = cap.read()
                if not ret:
                    has_camera = False
                    frame, _ = generate_synthetic_frame(iteration)
            else:
                frame, _ = generate_synthetic_frame(iteration)
            
            # 2. Sensor Data Simulation
            temp = round(random.uniform(50.0, 95.0), 2)
            
            # 3. Vision Processing (Defect Detection via Canny Edges)
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            edges = cv2.Canny(gray, 100, 200)
            
            # Defect score calculation
            defect_score = round(float(edges.sum()) / 1000000.0, 2)
            
            # 4. Status Check & Emergency Interlock Trip Logic
            if temp > 85 and defect_score > 5:
                status = "CRITICAL: STOP MACHINE"
                color = (0, 0, 255) # Red
                control_signal = "EMERGENCY_STOP: CRITICAL_DEFECT_OR_OVERHEAT"
            elif temp > 85:
                status = "CRITICAL: OVERHEATING"
                color = (0, 140, 255) # Orange
                control_signal = "EMERGENCY_STOP: OVERHEAT"
            elif defect_score > 5:
                status = "CRITICAL: CRACK_DETECTED"
                color = (0, 0, 255) # Red
                control_signal = "EMERGENCY_STOP: CRACK_DETECTED"
            else:
                status = "System Healthy"
                color = (0, 255, 0) # Green
                control_signal = "RUN"

            # Check manual override in machine_control.txt
            current_control = "RUN"
            if CONTROL_PATH.exists():
                try:
                    current_control = CONTROL_PATH.read_text().strip()
                except Exception:
                    pass
            
            # Update hardware trip output unless manual override is active
            if not current_control.startswith("MANUAL_STOP"):
                try:
                    CONTROL_PATH.write_text(control_signal)
                except Exception as e:
                    print(f"Error updating machine_control: {e}")

            # 5. Database Logging
            try:
                conn = sqlite3.connect(DB_PATH)
                cursor = conn.cursor()
                cursor.execute("INSERT INTO telemetry (temp, vibration, machine_status) VALUES (?, ?, ?)", 
                               (temp, defect_score, status))
                conn.commit()
                conn.close()
            except Exception as e:
                print(f"DB Error: {e}")

            # 6. Annotate Frame with HUD overlay
            cv2.putText(frame, f"Temp: {temp}C", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
            cv2.putText(frame, f"Defect Score: {defect_score}", (10, 65), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            cv2.putText(frame, f"Status: {status}", (10, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
            cv2.putText(frame, f"Interlock: {control_signal}", (10, 135), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

            # Save annotated frame for Streamlit live dashboard view
            try:
                is_success, buffer = cv2.imencode(".jpg", frame)
                if is_success:
                    LATEST_FRAME_PATH.write_bytes(buffer.tobytes())
            except Exception as e:
                print(f"Frame write error: {e}")

            # Display GUI window if requested and supported
            if show_gui:
                try:
                    cv2.imshow('OmniVigil Core Sync', frame)
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
                except Exception:
                    show_gui = False

            print(f"[{time.strftime('%H:%M:%S')}] Temp: {temp}C | Defect: {defect_score} | Status: {status} | Interlock: {control_signal}")
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nStopping OmniVigil Core Sync gracefully...")
    finally:
        if cap.isOpened():
            cap.release()
        try:
            cv2.destroyAllWindows()
        except Exception:
            pass

if __name__ == "__main__":
    start_omnivigil_sync(show_gui=False)