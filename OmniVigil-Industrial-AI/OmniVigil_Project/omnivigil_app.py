import streamlit as st
import sqlite3
import pandas as pd
import time
import cv2
import numpy as np
import sys
from pathlib import Path
from PIL import Image

# -------------------------------------------------------------
# Configuration & Paths
# -------------------------------------------------------------
st.set_page_config(
    page_title="OmniVigil: Industrial Edge AI Guardian",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / 'omnivigil_factory.db'
CONTROL_PATH = BASE_DIR / 'machine_control.txt'
LATEST_FRAME_PATH = BASE_DIR / 'latest_frame.jpg'

# -------------------------------------------------------------
# Helper Functions
# -------------------------------------------------------------
def get_control_status():
    if CONTROL_PATH.exists():
        try:
            return CONTROL_PATH.read_text().strip()
        except Exception:
            return "UNKNOWN"
    return "UNKNOWN"

def set_control_status(status_str: str):
    try:
        CONTROL_PATH.write_text(status_str)
        return True
    except Exception as e:
        st.error(f"Failed to update interlock control: {e}")
        return False

def load_telemetry(limit: int = 50):
    if not DB_PATH.exists():
        return pd.DataFrame()
    try:
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query(
            f"SELECT * FROM telemetry ORDER BY id DESC LIMIT {limit}", 
            conn
        )
        conn.close()
        # Clean null machine_status
        if not df.empty and 'machine_status' in df.columns:
            df['machine_status'] = df['machine_status'].fillna('Normal (Heartbeat)')
        return df
    except Exception:
        return pd.DataFrame()

def get_db_stats():
    if not DB_PATH.exists():
        return {"count": 0, "size_kb": 0, "max_temp": 0, "avg_vib": 0}
    try:
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        count = cur.execute("SELECT COUNT(*) FROM telemetry").fetchone()[0]
        max_temp = cur.execute("SELECT MAX(temp) FROM telemetry").fetchone()[0] or 0.0
        avg_vib = cur.execute("SELECT AVG(vibration) FROM telemetry").fetchone()[0] or 0.0
        conn.close()
        size_kb = round(DB_PATH.stat().st_size / 1024, 1)
        return {"count": count, "size_kb": size_kb, "max_temp": round(max_temp, 2), "avg_vib": round(avg_vib, 2)}
    except Exception:
        return {"count": 0, "size_kb": 0, "max_temp": 0, "avg_vib": 0}

# -------------------------------------------------------------
# Sidebar
# -------------------------------------------------------------
st.sidebar.markdown("## 🛡️ OmniVigil Guard")
st.sidebar.markdown("### ⚙️ Hardware Interlock Control")

control_state = get_control_status()
if "EMERGENCY_STOP" in control_state or "MANUAL_STOP" in control_state:
    st.sidebar.error(f"🛑 **TRIPPED**: `{control_state}`")
else:
    st.sidebar.success(f"🟢 **STATUS**: `{control_state}`")

col_btn1, col_btn2 = st.sidebar.columns(2)
with col_btn1:
    if st.button("🛑 TRIP STOP", use_container_width=True, help="Trigger manual Emergency Stop interlock"):
        set_control_status("MANUAL_STOP: USER_TRIGGERED")
        st.sidebar.warning("Manual Emergency Stop engaged!")
        time.sleep(0.5)
        st.rerun()

with col_btn2:
    if st.button("🔄 RESET RUN", use_container_width=True, help="Reset interlock to RUN state"):
        set_control_status("RUN")
        st.sidebar.success("Interlock reset to RUN!")
        time.sleep(0.5)
        st.rerun()

st.sidebar.markdown("---")
st.sidebar.markdown("### 🗄️ Edge Database Telemetry")
db_stats = get_db_stats()
st.sidebar.write(f"• **Total Records**: {db_stats['count']:,}")
st.sidebar.write(f"• **Database Size**: {db_stats['size_kb']} KB")
st.sidebar.write(f"• **Peak Temp Logged**: {db_stats['max_temp']} °C")
st.sidebar.write(f"• **Mean Vibration**: {db_stats['avg_vib']} mm/s")

st.sidebar.markdown("---")
st.sidebar.markdown("**OmniVigil Architecture Suite**")
st.sidebar.caption("Author: Kunal Nevage | Production Edge AI Deployment")

auto_refresh = st.sidebar.checkbox("Auto-refresh (every 2s)", value=True)

# -------------------------------------------------------------
# Main Header
# -------------------------------------------------------------
st.title("🛡️ OmniVigil: Industrial Edge AI & IoT Machine Guardian")
st.caption("Synchronous Multimodal Machine Health Surveillance & Automated Safety Failsafe")

# -------------------------------------------------------------
# Content Tabs
# -------------------------------------------------------------
tab_live, tab_analytics, tab_arch = st.tabs([
    "📡 Live Supervisory Console", 
    "📈 Incident Analytics & Reports", 
    "🏗️ Architecture & Health"
])

df_recent = load_telemetry(limit=30)

with tab_live:
    if not df_recent.empty:
        latest = df_recent.iloc[0]
        temp_val = latest['temp']
        vib_val = latest['vibration']
        status_val = str(latest.get('machine_status') or 'Normal')
        is_critical = "CRITICAL" in status_val or "STOP" in status_val
        
        # Top KPI Metrics
        col1, col2, col3, col4 = st.columns(4)
        
        # Temp delta relative to previous reading
        temp_delta = None
        if len(df_recent) > 1:
            prev_temp = df_recent.iloc[1]['temp']
            temp_delta = f"{round(temp_val - prev_temp, 2)} °C"
            
        col1.metric("Thermal Sensor (°C)", f"{temp_val} °C", delta=temp_delta, delta_color="inverse")
        col2.metric("Defect / Vibration Index", f"{vib_val}")
        
        if is_critical:
            col3.error(f"**MACHINE ALARM**\n\n`{status_val}`")
        else:
            col3.success(f"**MACHINE HEALTHY**\n\n`{status_val}`")
            
        col4.info(f"**HARDWARE INTERLOCK**\n\n`{control_state}`")

        st.markdown("---")
        
        st.markdown("---")
        
        vision_mode = st.radio(
            "📷 Select Vision Inspection Mode:",
            ["📡 Automated Edge Line Feed (Continuous Camera Stream)", "📸 Interactive Browser Camera Scanner (Snap & Analyze Defects)"],
            horizontal=True
        )

        if vision_mode == "📡 Automated Edge Line Feed (Continuous Camera Stream)":
            v_col1, v_col2 = st.columns([1, 1])
            with v_col1:
                st.subheader("👁️ Live Optical Edge Inspection")
                if LATEST_FRAME_PATH.exists():
                    try:
                        img = Image.open(LATEST_FRAME_PATH)
                        st.image(img, caption="Real-Time Edge Defect Detection HUD Overlay", use_container_width=True)
                    except Exception:
                        st.info("Reading live camera feed...")
                else:
                    st.info("Camera inspection feed will appear here when `omnivigil_core_sync.py` is running.")
                    
            with v_col2:
                st.subheader("📉 Real-Time Sensor Telemetry Drift")
                chart_df = df_recent.copy().sort_values(by='id')
                st.line_chart(
                    chart_df.set_index('timestamp')[['temp']],
                    height=300
                )
        else:
            st.subheader("📸 Live Interactive Defect Scanner")
            st.caption("Point your laptop or industrial camera at a workpiece, material, or surface, and snap a frame to inspect for cracks.")
            
            cam_frame = st.camera_input("Capture frame for AI Edge Fracture Analysis")
            if cam_frame is not None:
                # Convert bytes to cv2 image
                file_bytes = np.asarray(bytearray(cam_frame.read()), dtype=np.uint8)
                cv_img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
                
                # Grayscale & Canny
                gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
                edges = cv2.Canny(gray, 100, 200)
                score = round(float(edges.sum()) / 1000000.0, 2)
                
                c_img1, c_img2 = st.columns(2)
                with c_img1:
                    st.image(cam_frame, caption="Captured Raw Frame", use_container_width=True)
                with c_img2:
                    st.image(edges, caption=f"Canny Edge Defect Map (Defect Score: {score})", use_container_width=True)
                
                # Verdict
                if score > 4.0:
                    st.error(f"🛑 **CRITICAL DEFECT DETECTED!** High edge density detected ({score} score). Surface fractures / cracks likely present!")
                elif score > 2.0:
                    st.warning(f"⚠️ **MODERATE ANOMALY DETECTED** (Score: {score}). Surface roughness or micro-textures detected.")
                else:
                    st.success(f"🟢 **SURFACE PASS**: Clean structural profile (Score: {score}). No significant cracks detected.")

        st.markdown("---")
        st.subheader("📋 Recent Factory Telemetry Logs")
        display_df = df_recent[['id', 'timestamp', 'temp', 'vibration', 'machine_status']].head(15)
        st.dataframe(display_df, use_container_width=True, hide_index=True)

    else:
        st.warning("⚠️ No telemetry records found in `omnivigil_factory.db`.")
        st.info("Run `python OmniVigil_Project/omnivigil_core_sync.py` to start the live synchronization loop.")

with tab_analytics:
    st.subheader("📊 Historical Maintenance & Incident Analytics")
    if not df_recent.empty:
        # Load larger history for analytics
        full_df = load_telemetry(limit=500)
        
        c_an1, c_an2, c_an3, c_an4 = st.columns(4)
        c_an1.metric("Telemetry Sample Size", f"{len(full_df):,}")
        c_an2.metric("Peak Temperature", f"{full_df['temp'].max()} °C")
        c_an3.metric("Average Vibration", f"{full_df['vibration'].mean():.2f} mm/s")
        overheat_count = len(full_df[full_df['temp'] > 75])
        c_an4.metric("Elevated Heat Events (>75°C)", f"{overheat_count}")
        
        st.markdown("#### High Temperature Danger Zone Logs (> 70°C)")
        danger_df = full_df[full_df['temp'] > 70]
        st.dataframe(danger_df, use_container_width=True, hide_index=True)
        
        # CSV Export
        csv_data = full_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Export Full Telemetry (CSV)",
            data=csv_data,
            file_name="omnivigil_telemetry_export.csv",
            mime="text/csv"
        )
    else:
        st.info("No historical data to display.")

with tab_arch:
    st.subheader("🏗️ System Architecture & Edge Topology")
    st.markdown("""
    **OmniVigil** operates as an edge computing solution designed for low-latency industrial inspection lines:
    
    1. **Edge Computer Vision (`omnivigil_core_sync.py`)**:
       - Ingests high-frequency visual frames from optical line cameras.
       - Converts color channels to grayscale and applies OpenCV Canny Edge gradient filtering.
       - Computes a normalized contour defect coefficient.
    
    2. **Sensor Telemetry Sync & Hardware Interlock**:
       - Concurrently samples vibration and thermistor inputs.
       - Writes immediate hardware trip signals to `machine_control.txt` on compound thermal/structural alarms.
       - Persists edge event records to `omnivigil_factory.db` with sub-millisecond overhead.
       
    3. **Supervisory Dashboard (`omnivigil_app.py`)**:
       - Delivers a live operational console for plant managers and technicians.
       - Provides manual emergency shutoff capabilities.
    """)
    st.code("""
    [Industrial Camera / Optical Sensor] ---> [Canny Edge Defect Extraction]
                                                          |
    [Thermal & Vibration Telemetry]       ---> [Fusion Engine: omnivigil_core_sync.py]
                                                          |
                                           +--------------+--------------+
                                           |                             |
                                  [machine_control.txt]         [omnivigil_factory.db]
                                  (Hardware E-Stop Trip)        (Local SQLite Telemetry)
                                                                         |
                                                                [Streamlit Dashboard]
    """, language="text")

# -------------------------------------------------------------
# Auto-Refresh Mechanism
# -------------------------------------------------------------
if auto_refresh:
    time.sleep(2)
    st.rerun()