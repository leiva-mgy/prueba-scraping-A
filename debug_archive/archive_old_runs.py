
import os
import shutil
from datetime import datetime

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

files_to_archive = ["resultados_anonima.xlsx", "progress.json", "category_status.json"]

if not os.path.exists("archive"):
    os.makedirs("archive")

for f in files_to_archive:
    if os.path.exists(f):
        target = f"archive/{f}_{timestamp}.bak"
        shutil.move(f, target)
        print(f"Archived {f} to {target}")
    else:
        print(f"{f} not found, nothing to archive.")
