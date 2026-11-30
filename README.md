# OmniVigil Industrial AI

An AI-powered industrial monitoring, computer vision, and visualization system built with Python and Streamlit.

## Features

- **Computer Vision Monitoring (`omnivigil_vision.py`):** Processes visual feeds for industrial inspection and real-time detection.
- **System Heartbeat & Health Tracking (`omnivigil_heartbeat.py`):** Monitors operational status and continuous system uptime.
- **Interactive Dashboard (`omnivigil_visualizer.py`):** Visualizes telemetry, alerts, and inspection results using Streamlit.
- **Container-Ready Setup (`Dockerfile`):** Supports consistent deployment across environments.

## Project Structure

```text
OmniVigil-Industrial-AI/
├── OmniVigil_Project/
│   ├── omnivigil_vision.py       # Computer vision processing module
│   ├── omnivigil_heartbeat.py    # System health and heartbeat monitor
│   └── omnivigil_visualizer.py   # Streamlit visualization interface
├── .streamlit/                   # Streamlit configuration
├── start.py                      # Main application entry point
├── run_omnivigil.bat             # Windows quick-launch script
├── requirements.txt              # Python dependencies
└── Dockerfile                    # Docker container setup
