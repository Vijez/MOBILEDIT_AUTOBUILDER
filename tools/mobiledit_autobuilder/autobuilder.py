import json
import os
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.abspath(os.path.join(ROOT, "../.."))

def load_config():
    path = os.path.join(PROJECT, "config/project.json")
    with open(path) as f:
        return json.load(f)

def status():
    cfg = load_config()

    print("========== MOBILEDIT AUTOBUILDER ==========")
    print("Project:", cfg["project"])
    print("Completed blocks:", cfg["completed_blocks"])
    print("Next block:", cfg["next_block"])
    print("Target blocks:", cfg["target_blocks"])
    print("Execution mode:", cfg["execution_mode"])
    print("Controller:", cfg["controller"])
    print("Heavy compute:", cfg["heavy_compute"])

    print("\nEngine status: READY FOR GRAPH ANALYSIS")
    print("Model inference: NOT CONFIGURED")

if __name__ == "__main__":
    status()
