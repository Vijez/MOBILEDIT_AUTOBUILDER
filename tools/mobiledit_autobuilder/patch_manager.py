import os
import shutil
from datetime import datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
BACKUP_DIR = os.path.join(ROOT, "backups")

def backup_file(source):
    if not os.path.isfile(source):
        raise FileNotFoundError(source)

    os.makedirs(BACKUP_DIR, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    name = os.path.basename(source)
    destination = os.path.join(
        BACKUP_DIR, f"{name}.{timestamp}.bak"
    )

    shutil.copy2(source, destination)
    print("BACKUP CREATED:", destination)
    return destination

def rollback(backup, destination):
    if not os.path.isfile(backup):
        raise FileNotFoundError(backup)

    shutil.copy2(backup, destination)
    print("ROLLBACK RESTORED:", destination)

if __name__ == "__main__":
    print("PATCH MANAGER READY")
    print("Backup directory:", BACKUP_DIR)
