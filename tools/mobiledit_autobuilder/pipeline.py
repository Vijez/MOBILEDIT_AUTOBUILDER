import sys
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

ANALYZERS = [
    ("Graph Intelligence", "scripts/graph_analyzer.py"),
    ("Attention Detector", "tools/mobiledit_autobuilder/attention_detector.py"),
    ("Dependency Analyzer", "tools/mobiledit_autobuilder/dependency_analyzer.py"),
    ("Block Dependency Mapper", "tools/mobiledit_autobuilder/block_dependency_mapper.py"),
]


def run_pipeline(model_path):
    model = Path(model_path).resolve()

    if not model.is_file():
        raise FileNotFoundError(f"Model not found: {model}")

    print("========== MOBILEDIT AUTOBUILDER v0.5 ==========")
    print("Model:", model)
    print()

    results = []

    for name, script in ANALYZERS:
        script_path = ROOT / script

        print(f"--- RUNNING: {name} ---")

        if not script_path.is_file():
            print("ERROR: Script not found:", script_path)
            results.append((name, False))
            continue

        try:
            result = subprocess.run(
                [sys.executable, str(script_path), str(model)],
                cwd=ROOT,
                capture_output=True,
                text=True
            )

            if result.stdout:
                print(result.stdout.strip())

            if result.stderr:
                print("STDERR:", result.stderr.strip())

            success = result.returncode == 0
            results.append((name, success))
            print("STATUS:", "PASS" if success else "FAIL")

        except Exception as error:
            print("EXECUTION ERROR:", error)
            results.append((name, False))

        print()

    print("========== PIPELINE SUMMARY ==========")

    for name, success in results:
        print(f"{name}: {'PASS' if success else 'FAIL'}")

    passed = sum(success for _, success in results)
    print(f"TOTAL: {passed}/{len(results)} PASSED")

    return passed == len(results)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python pipeline.py MODEL.onnx")
        raise SystemExit(1)

    success = run_pipeline(sys.argv[1])
    raise SystemExit(0 if success else 1)
