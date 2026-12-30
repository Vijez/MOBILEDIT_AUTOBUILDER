import os
import sys
import subprocess
import json

ROOT = os.path.dirname(os.path.abspath(__file__))
TEST = os.path.join(ROOT, "patch_test_check.py")
RUNNER = os.path.join(ROOT, "self_corrector.py")
ANALYZER = os.path.join(ROOT, "error_analyzer.py")

def run_test():
    print("\n========== AUTOBUILDER CONTROLLER ==========")

    result = subprocess.run(
        [sys.executable, RUNNER, sys.executable, TEST],
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.returncode == 0:
        print("ENGINE STATUS: TEST PASSED")
        return True

    print("ENGINE STATUS: TEST FAILED")
    if result.stderr:
        print(result.stderr)

    print("\n========== ERROR ANALYSIS ==========")
    subprocess.run([sys.executable, ANALYZER])
    return False

if __name__ == "__main__":
    success = run_test()
    sys.exit(0 if success else 1)
