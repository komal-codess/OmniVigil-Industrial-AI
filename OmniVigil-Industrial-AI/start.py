import sys
import subprocess
import time
import os
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

BASE_DIR = Path(__file__).parent.resolve()
PROJECT_DIR = BASE_DIR / "OmniVigil_Project"

def main():
    print("=" * 65)
    print("🛡️  OmniVigil: Industrial Edge AI & IoT Machine Guardian")
    print("=" * 65)

    # 1. Verify Database
    db_script = PROJECT_DIR / "database_setup.py"
    print("\n[1/3] Verifying factory edge database...")
    subprocess.run([sys.executable, str(db_script)], check=True)

    # 2. Start Core Sync Worker (Vision + Telemetry + Trip Interlock)
    print("\n[2/3] Starting Core Edge Sync Loop in background...")
    sync_script = PROJECT_DIR / "omnivigil_core_sync.py"
    sync_log = PROJECT_DIR / "core_sync.log"
    log_file = open(sync_log, "a", encoding="utf-8", errors="replace")
    sync_proc = subprocess.Popen(
        [sys.executable, str(sync_script)],
        cwd=str(PROJECT_DIR),
        stdout=log_file,
        stderr=subprocess.STDOUT
    )

    # Give the sync process a moment to initialize
    time.sleep(2)

    # 3. Launch Streamlit Operations Dashboard
    app_script = PROJECT_DIR / "omnivigil_app.py"
    print("\n[3/3] Launching OmniVigil Supervisory Dashboard at http://localhost:8501 ...")
    print("      (Press Ctrl+C in this terminal to shut down all services)\n")

    cmd = [
        sys.executable, "-m", "streamlit", "run",
        str(app_script),
        "--server.port=8501",
        "--server.address=0.0.0.0",
        "--server.headless=true",
        "--browser.gatherUsageStats=false"
    ]

    env = os.environ.copy()
    env["STREAMLIT_SERVER_HEADLESS"] = "true"
    env["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"

    try:
        streamlit_proc = subprocess.Popen(cmd, cwd=str(PROJECT_DIR), env=env)
        streamlit_proc.wait()
    except KeyboardInterrupt:
        print("\n[Shutdown] Stopping OmniVigil services...")
    finally:
        sync_proc.terminate()
        try:
            sync_proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            sync_proc.kill()
        print("OmniVigil gracefully stopped.")

if __name__ == "__main__":
    main()
