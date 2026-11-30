# 🛡️ OmniVigil: Industrial Edge AI & IoT Machine Guardian

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Computer%20Vision-OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white" alt="OpenCV" />
  <img src="https://img.shields.io/badge/UI-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit" />
  <img src="https://img.shields.io/badge/Database-SQLite3-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite" />
  <img src="https://img.shields.io/badge/Architecture-Edge%20AI%20%2F%20IoT-00897B?style=for-the-badge" alt="Edge AI" />
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License" />
</p>

An integrated Industrial Internet of Things (**IIoT**) and **Edge Computer Vision** surveillance suite developed by **Kunal Nevage**. **OmniVigil** fuses real-time optical surface defect detection with simulated machine telemetry (thermal & vibration sensors) to trigger automated fail-safe emergency shutdowns and feed an interactive real-time supervisory control dashboard.

---

## 🎯 Objective

In Industry 4.0 manufacturing lines, isolated sensor systems create dangerous blind spots. A machine can experience structural micro-cracks before thermal sensors trigger, or run hot without showing visual damage.

**OmniVigil** bridges this gap by providing:
- **Multimodal Anomaly Detection**: Synchronizing high-speed optical edge crack detection with physical sensor telemetry.
- **Sub-Second Automated Fail-Safe**: Writing hardware trip codes (`machine_control.txt`) to halt industrial machinery before catastrophic failure occurs.
- **Real-Time Supervisory Dashboard**: Serving machine health telemetry, alert logs, and operational KPIs via an intuitive Streamlit interface.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph Data Acquisition
        CAM["📷 Industrial Camera / Webcam"] -->|Real-Time Frames| CV["OpenCV Canny Edge Detection"]
        SENS["🌡️ Vibration & Thermal Sensors"] -->|Simulated Telemetry| HB["Heartbeat Daemon"]
    end

    subgraph Core Processing & Synchronization
        CV --> SYNC["⚙️ omnivigil_core_sync.py"]
        HB --> DB[("🗄️ omnivigil_factory.db\nSQLite")]
        SYNC -->|Log Telemetry| DB
        SYNC -->|Defect or Overheat Detected| TRIP["🛑 machine_control.txt\nEmergency Stop Signal"]
    end

    subgraph Visualization & Analytics
        DB --> ST["📊 Streamlit Web Dashboard\n(omnivigil_app.py)"]
        DB --> PLOT["📈 Matplotlib Analytics\n(omnivigil_visualizer.py)"]
    end
```

---

## ✨ Key Features

- **👁️ Live Computer Vision Guard (`omnivigil_vision.py`)**:
  - Leverages OpenCV's Canny edge detection algorithm and contour extraction to detect physical fractures, surface cracks, and geometric anomalies in real time.
- **💓 Smart Telemetry Heartbeat (`omnivigil_heartbeat.py`)**:
  - Simulates industrial IoT sensor inputs, continuously generating vibration (mm/s) and temperature (°C) telemetry and persisting records to SQLite.
- **⚡ Core Synchronization & Failsafe Controller (`omnivigil_core_sync.py`)**:
  - Harmonizes visual inspections with sensor metrics.
  - Automatically writes `EMERGENCY_STOP: CRACK_DETECTED` or `EMERGENCY_STOP: OVERHEATING` signals to hardware interlocks.
- **📊 Real-Time Streamlit Operations Dashboard (`omnivigil_app.py`)**:
  - Live metric KPI cards (Current Temp, Vibration, Machine Status).
  - Dynamic line charts tracking thermal drift against safety thresholds.
- **📈 Exploratory Data Analytics (`omnivigil_analytics.py` & `visualizer.py`)**:
  - Pandas-driven historical analysis and Matplotlib reporting for post-incident maintenance reviews.

---

## 🛠️ Tech Stack Used

| Layer | Component | Description |
|---|---|---|
| **Computer Vision** | [OpenCV](https://opencv.org/) (`opencv-python`) | High-speed video ingestion and edge defect filtering |
| **Backend Runtime** | Python 3.10+ | Edge controller logic and event loops |
| **Database** | SQLite3 | Local edge database for sub-millisecond writes |
| **Dashboard UI** | [Streamlit](https://streamlit.io/) | Interactive real-time operations console |
| **Data Analysis** | Pandas, Matplotlib | Historical telemetry aggregation and visual reporting |

---

## 📁 Repository Structure

```plaintext
OmniVigil-Industrial-AI/
├── OmniVigil_Project/
│   ├── database_setup.py       # Provisions factory SQLite schema & tables
│   ├── omnivigil_core_sync.py  # Central fusion controller (Vision + Telemetry + Trip)
│   ├── omnivigil_vision.py     # Standalone camera edge crack detection
│   ├── omnivigil_heartbeat.py  # Simulated IoT sensor telemetry generator
│   ├── omnivigil_app.py        # Streamlit supervisory operations dashboard
│   ├── omnivigil_analytics.py  # SQL to Pandas telemetry aggregation
│   ├── omnivigil_visualizer.py # Matplotlib historical telemetry plotter
│   ├── machine_control.txt     # Interlock signal output (RUN / EMERGENCY_STOP)
│   └── omnivigil_factory.db    # Embedded factory database
└── README.md                   # System documentation and operational runbook
```

---

## ⚙️ Installation & Setup

### 1. Clone the Repository
```bash
git clone https://github.com/kunalnevage10-lgtm/OmniVigil-Industrial-AI.git
cd OmniVigil-Industrial-AI
```

### 2. Set Up Virtual Environment
```bash
# Windows
python -m venv venv
.\venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install opencv-python streamlit pandas matplotlib
```

### 4. Initialize Factory Database
```bash
cd OmniVigil_Project
python database_setup.py
```

---

## 🚀 Running the System

To experience the full end-to-end synchronized ecosystem, run the modules across separate terminal windows:

### Terminal 1: Run the Core Sync & Vision Loop
```bash
python omnivigil_core_sync.py
```
*(Starts the optical camera feed and checks for edge cracks)*

### Terminal 2: Run the Operations Dashboard
```bash
streamlit run omnivigil_app.py
```
*(Opens the live supervisory monitoring screen at `http://localhost:8501`)*

### Terminal 3: View Historical Trend Visualizations (Optional)
```bash
python omnivigil_visualizer.py
```

---

## 🛡️ License

This project is licensed under the [MIT License](LICENSE).
