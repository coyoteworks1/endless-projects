#!/usr/bin/env python3
import csv
import io
import json
import subprocess
import urllib.request
from pathlib import Path

# Replace with your published Google Sheet CSV URL:
# File -> Share -> Publish to web -> Select the 'Projects' tab -> CSV
CSV_URL = "https://docs.google.com/spreadsheets/d/e/2PACX-1vTFVARkZ160QvxiT6ejYf57K07P5FlQxbV0K-jWMBPMoB-tSPQ5rjbYlD0Cbl_EMvAK5f5oQi86rIox/pub?gid=1077537317&single=true&output=csv"

OUT_FILE = Path("data/projects.json")
ARCHIVED_VALUES = {"true", "yes", "y", "1", "archived"}

def main():
    req = urllib.request.Request(CSV_URL, headers={"User-Agent": "coyoteworks-sync/1.0"})
    with urllib.request.urlopen(req) as resp:
        raw = resp.read().decode("utf-8")

    rows = list(csv.reader(io.StringIO(raw)))
    if len(rows) < 2:
        raise SystemExit("Sheet needs at least Row 1 (PRIVATE flags) and Row 2 (headers).")

    flag_row = rows[0]     # Row 1: PRIVATE flags + button area
    header_row = rows[1]   # Row 2: Column titles
    data_rows = rows[2:]   # Row 3+: Project rows

    # Build list of (col_index, header_name) for non-PRIVATE, non-empty columns
    public_cols = []
    archived_idx = None
    for idx, header in enumerate(header_row):
        h = header.strip()
        if not h:
            continue
        if h.lower().startswith("archived"):
            archived_idx = idx
            continue  # Don't expose ARCHIVED? column publicly
        flag = flag_row[idx].strip().upper() if idx < len(flag_row) else ""
        if "PRIVATE" in flag:
            continue
        public_cols.append((idx, h))

    projects = []
    for row in data_rows:
        # Skip completely blank rows
        if not any(cell.strip() for cell in row):
            continue
        # Skip rows marked archived
        if archived_idx is not None and archived_idx < len(row):
            if row[archived_idx].strip().lower() in ARCHIVED_VALUES:
                continue

        entry = {}
        for idx, name in public_cols:
            val = row[idx].strip() if idx < len(row) else ""
            # Clean key name for convenient Hugo template access
            key = name.lower().replace(" ", "_").replace("?", "")
            entry[key] = val

        # Skip rows that have no visible project data at all
        if any(entry.values()):
            projects.append(entry)

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(json.dumps(projects, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(projects)} active projects to {OUT_FILE}")

    # Optional: auto-commit and push only if data/projects.json changed
    diff = subprocess.run(["git", "diff", "--quiet", str(OUT_FILE)])
    if diff.returncode != 0:
        subprocess.run(["git", "add", str(OUT_FILE)], check=True)
        subprocess.run(["git", "commit", "-m", "Sync projects from MASTER_PROJECT_TRACKER"], check=True)
        subprocess.run(["git", "push", "origin", "main"], check=True)
        print("Committed and pushed updated projects.json.")
    else:
        print("No changes in projects.json; nothing pushed.")

if __name__ == "__main__":
    main()
