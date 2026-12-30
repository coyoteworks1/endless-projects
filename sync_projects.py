#!/usr/bin/env python3
import csv
import io
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

OUTPUT_PATH = Path("data/projects.json")
PRIVATE_COL_INDEX = 12  # Column M (0-based)
ARCHIVE_COL_INDEX = 11  # Column L (0-based)


def load_dotenv_if_present(dotenv_path: Path = Path(".env")) -> None:
    if not dotenv_path.is_file():
        return
    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        os.environ.setdefault(key, val)


def get_csv_url() -> str:
    load_dotenv_if_present()
    url = os.environ.get("PROJECT_TRACKER_CSV_URL", "").strip()
    if not url:
        sys.exit(
            "ERROR: PROJECT_TRACKER_CSV_URL is not set. "
            "Export it in your shell, add it to .env, or pass it via CI env."
        )
    return url


def to_snake_case(header: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "_", header.strip().lower()).strip("_")


def fetch_csv_rows(url: str) -> list[list[str]]:
    req = urllib.request.Request(url, headers={"User-Agent": "coyoteworks-sync/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        text = resp.read().decode("utf-8-sig")
    return list(csv.reader(io.StringIO(text)))


def filter_projects(rows: list[list[str]]) -> list[dict[str, str]]:
    if len(rows) < 3:
        return []

    privacy_flags = rows[0]  # Row 1: "PRIVATE" markers per column
    headers = rows[1]        # Row 2: Column names

    # Keep only column indexes NOT marked "PRIVATE" in row 1
    public_cols = []
    for idx, header in enumerate(headers):
        flag = privacy_flags[idx].strip().upper() if idx < len(privacy_flags) else ""
        if flag == "PRIVATE" or not header.strip():
            continue
        public_cols.append((idx, to_snake_case(header)))

    projects = []
    for row in rows[2:]:  # Row 3 and down
        if not any(cell.strip() for cell in row):
            continue

        # Column M (0-based 12): exclude PRIVATE rows before building an entry
        private_val = (
            row[PRIVATE_COL_INDEX].strip().lower()
            if PRIVATE_COL_INDEX < len(row)
            else ""
        )
        if private_val in {"private", "yes", "true", "1", "y"}:
            continue

        # Column L (0-based 11): exclude archived rows
        archived_val = (
            row[ARCHIVE_COL_INDEX].strip().lower()
            if ARCHIVE_COL_INDEX < len(row)
            else ""
        )
        if archived_val in {"yes", "true", "1", "y", "archived"}:
            continue

        entry = {
            key: (row[idx].strip() if idx < len(row) else "")
            for idx, key in public_cols
        }
        # Guard against trailing/blank-only rows slipping in
        if not entry.get("name"):
            continue
        projects.append(entry)

    return projects


def main() -> None:
    csv_url = get_csv_url()
    rows = fetch_csv_rows(csv_url)
    if len(rows) < 2:
        sys.exit("ERROR: Sheet needs at least Row 1 (PRIVATE flags) and Row 2 (headers).")

    projects = filter_projects(rows)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(
        json.dumps(projects, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(projects)} public projects to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
