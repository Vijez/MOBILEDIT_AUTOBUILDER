import json
import glob
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
LOG_DIR = os.path.join(ROOT, "logs")

RULES = {
    "SyntaxError": "Periksa sintaks dan indentasi kode.",
    "NameError": "Periksa nama variabel atau fungsi.",
    "ModuleNotFoundError": "Periksa dependensi Python.",
    "ImportError": "Periksa modul dan nama import.",
    "ValueError": "Periksa nilai dan bentuk data.",
    "TypeError": "Periksa tipe argumen dan operasi.",
    "KeyError": "Periksa nama key pada dictionary.",
    "IndexError": "Periksa batas indeks array."
}

def analyze_latest():
    files = sorted(glob.glob(
        os.path.join(LOG_DIR, "run_*.json")
    ))

    if not files:
        print("Tidak ada log.")
        return

    with open(files[-1]) as f:
        report = json.load(f)

    error = report.get("stderr", "")

    print("========== ERROR ANALYSIS ==========")

    for error_type, advice in RULES.items():
        if error_type in error:
            print("ERROR TYPE:", error_type)
            print("SUGGESTION:", advice)
            return

    print("Tidak ditemukan pola error yang dikenal.")
    print("Perlu analisis lebih lanjut.")

if __name__ == "__main__":
    analyze_latest()
