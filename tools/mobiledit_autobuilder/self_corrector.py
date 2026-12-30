import subprocess
import sys
import os
import json
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(ROOT, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

def run_and_capture(command):
    result = subprocess.run(
        command,
        capture_output=True,
        text=True
    )

    report = {
        "command": command,
        "success": result.returncode == 0,
        "return_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "time": datetime.now().isoformat()
    }

    filename = datetime.now().strftime("run_%Y%m%d_%H%M%S_%f.json")
    path = os.path.join(LOG_DIR, filename)

    with open(path, "w") as f:
        json.dump(report, f, indent=2)

    print("SUCCESS:", report["success"])
    print("RETURN CODE:", report["return_code"])
    print("LOG:", path)

    if result.stdout:
        print("\nOUTPUT:\n", result.stdout)

    if result.stderr:
        print("\nERROR:\n", result.stderr)

    return report

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python self_corrector.py COMMAND [ARGS...]")
        raise SystemExit(1)

    run_and_capture(sys.argv[1:])
