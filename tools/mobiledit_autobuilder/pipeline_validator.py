import json
from pathlib import Path

REPORTS = {
    "graph": "reports/graph_report.json",
    "attention": "reports/attention_report.json",
    "dependency": "reports/dependency_report.json",
    "block_dependency": "reports/block_dependency_report.json"
}


def validate_report(name, path):
    if path is None:
        return False, "No JSON report configured"

    file = Path(path)

    if not file.is_file():
        return False, f"Missing report: {path}"

    try:
        data = json.loads(file.read_text(encoding="utf-8"))
    except Exception as error:
        return False, f"Invalid JSON: {error}"

    if not isinstance(data, dict):
        return False, "Report root must be an object"

    if name == "graph":
        if not isinstance(data.get("nodes"), int):
            return False, "Invalid node count"
        if not isinstance(data.get("blocks"), dict):
            return False, "Invalid blocks section"

    elif name == "attention":
        if not isinstance(data.get("detected_blocks"), int):
            return False, "Invalid detected_blocks"
        if not isinstance(data.get("blocks"), dict):
            return False, "Invalid blocks section"

    elif name == "dependency":
        if not isinstance(data.get("nodes"), int):
            return False, "Invalid node count"
        if not isinstance(data.get("dependencies"), list):
            return False, "Invalid dependencies"

    elif name == "block_dependency":
        if not isinstance(data.get("dependencies"), list):
            return False, "Invalid dependencies"
        if not isinstance(data.get("blocks"), dict):
            return False, "Invalid blocks section"

    return True, "Valid"


def main():
    print("========== PIPELINE VALIDATOR v0.6 ==========")

    passed = 0

    for name, path in REPORTS.items():
        ok, message = validate_report(name, path)
        print(f"{name}: {'PASS' if ok else 'FAIL'} - {message}")
        passed += int(ok)

    print(f"VALIDATION: {passed}/{len(REPORTS)}")

    return passed == len(REPORTS)


if __name__ == "__main__":
    raise SystemExit(0 if main() else 1)
