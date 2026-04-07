import subprocess
import sys
import os
import time
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')


# --------------------------------------------------------
# UTIL: Run a python script and stream output live
# --------------------------------------------------------
def run_step(name, script_path):
    print("\n" + "="*70)
    print(f"[🔥] STARTING: {name}")
    print("="*70)

    if not Path(script_path).exists():
        print(f"[❌] ERROR: Script not found → {script_path}")
        sys.exit(1)

    # Run and stream output
    process = subprocess.Popen(
        [sys.executable, script_path],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1
    )

    # Live output streaming
    for line in process.stdout:
        print(line, end="")

    process.wait()

    # Check exit code
    if process.returncode != 0:
        print("\n" + "-"*70)
        print(f"[❌] FAILURE in {name}")
        print(process.stderr.read())
        print("-"*70)
        sys.exit(1)

    print(f"[✓] COMPLETED: {name}")
    print("="*70)
    time.sleep(1)


# --------------------------------------------------------
# MAIN ORCHESTRATION
# --------------------------------------------------------
def main():
    print("\n" + "="*70)
    print("🚀 RAWIB DHURANDHAR ORCHESTRATION ENGINE INITIALISED 🚀")
    print("="*70)
    time.sleep(1)

    # 1. UMS Auto Fetcher
    run_step("UMS AUTO FETCHER", r"D:\RAWIB\ums_auto.py")

    # 2. Gmail Fetcher
    run_step("GMAIL FETCHER", r"D:\RAWIB\gmail_fetcher.py")

    # 3. Extractor (LLM Structured Intel Extraction)
    run_step("INTELLIGENCE EXTRACTOR", r"D:\RAWIB\IB\extractor.py")

    # 4. Categoriser (Urgency / Deadline / Type classification)
    run_step("INTELLIGENCE CATEGORISER", r"D:\RAWIB\IB\categoriser.py")

    # 5. Strategist (SMART Strategy Builder)
    run_step("STRATEGIST ENGINE", r"D:\RAWIB\IB\strategist.py")

    # 6. WhatsApp Sender
    run_step("WHATSAPP SENDER", r"D:\RAWIB\interface\sender.py")

    print("\n" + "="*70)
    print("🎯 ALL OPERATIONS COMPLETED SUCCESSFULLY")
    print("🔥 DHURANDHAR REPORTED SUCCESSFULLY\n OVER")
    print("="*70)


if __name__ == "__main__":
    main()
