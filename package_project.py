"""
package_project.py
==================
Packages all project deliverables into a clean, standalone ZIP archive:
Ride_Hailing_Taxi_Trip_Analysis_Project_18.zip

Excludes virtual environments, compiler caches, and temporary directories.
"""

import os
import zipfile

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ZIP_NAME = "Ride_Hailing_Taxi_Trip_Analysis_Project_18.zip"
ZIP_PATH = os.path.join(BASE_DIR, ZIP_NAME)

EXCLUDE_DIRS = {
    ".venv", ".uv_python", ".uv_cache", ".pytest_cache", 
    "__pycache__", ".git", ".idea", ".vscode"
}
EXCLUDE_EXTS = {".pyc", ".pyo", ".pyd"}

def package():
    print(f"[PACKAGE] Packaging deliverables into {ZIP_NAME}...")
    
    if os.path.exists(ZIP_PATH):
        os.remove(ZIP_PATH)

    total_files = 0
    with zipfile.ZipFile(ZIP_PATH, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(BASE_DIR):
            # Modify dirs in-place to skip excluded directories
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]

            for file in files:
                if file == ZIP_NAME or file == "package_project.py":
                    continue
                if any(file.endswith(ext) for ext in EXCLUDE_EXTS):
                    continue

                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, BASE_DIR)
                
                # Exclude if within excluded path
                path_parts = set(rel_path.split(os.sep))
                if path_parts.intersection(EXCLUDE_DIRS):
                    continue

                zf.write(full_path, arcname=rel_path)
                total_files += 1

    file_size_mb = os.path.getsize(ZIP_PATH) / (1024 * 1024)
    print(f"[SUCCESS] Packaged {total_files} files into {ZIP_PATH} ({file_size_mb:.2f} MB)")

if __name__ == "__main__":
    package()
