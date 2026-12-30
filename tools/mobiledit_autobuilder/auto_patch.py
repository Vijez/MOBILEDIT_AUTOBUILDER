import os
import ast
import shutil
import tempfile
import difflib
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
BACKUP_DIR = os.path.join(ROOT, "backups")
os.makedirs(BACKUP_DIR, exist_ok=True)

def generate_patch(source, old_text, new_text):
    if not os.path.isfile(source):
        raise FileNotFoundError(source)

    with open(source, "r", encoding="utf-8") as f:
        original = f.read()

    if old_text not in original:
        raise ValueError("Target code not found. Patch cancelled.")

    if original.count(old_text) != 1:
        raise ValueError("Target is not unique. Patch cancelled.")

    updated = original.replace(old_text, new_text, 1)

    print("\n========== PATCH PREVIEW ==========")
    diff = difflib.unified_diff(
        original.splitlines(True),
        updated.splitlines(True),
        fromfile="original",
        tofile="patched"
    )
    print("".join(diff))

    return updated

def validate_python(code):
    ast.parse(code)
    return True

def apply_patch(source, old_text, new_text):
    updated = generate_patch(source, old_text, new_text)

    validate_python(updated)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    backup = os.path.join(
        BACKUP_DIR,
        os.path.basename(source) + "." + timestamp + ".bak"
    )

    shutil.copy2(source, backup)

    directory = os.path.dirname(os.path.abspath(source))

    fd, temporary = tempfile.mkstemp(
        prefix=".autopatch_",
        dir=directory
    )

    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(updated)

        with open(temporary, "r", encoding="utf-8") as f:
            validate_python(f.read())

        os.replace(temporary, source)

    except Exception:
        if os.path.exists(temporary):
            os.remove(temporary)
        shutil.copy2(backup, source)
        raise

    print("\nPATCH APPLIED: SUCCESS")
    print("BACKUP:", backup)

if __name__ == "__main__":
    print("AUTO PATCH GENERATOR v1")
    print("Python AST validation: ENABLED")
    print("Backup protection: ENABLED")
    print("Atomic file replacement: ENABLED")
