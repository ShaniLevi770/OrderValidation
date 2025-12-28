import csv
from pathlib import Path
from typing import Dict, List, Tuple
from wsgiref import headers
from .constants import REQUIRED_HEADERS



def read_orders_csv(path: Path) -> Tuple[List[Dict[str, str]], List[str]]:
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path.resolve()}")

    with path.open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("CSV file has no header row.")

        headers = {h.strip().lower() for h in reader.fieldnames}
        missing = REQUIRED_HEADERS - headers
        if missing:
            raise ValueError(f"CSV is missing required columns: {sorted(REQUIRED_HEADERS)}")

        fieldnames = [h.strip() for h in reader.fieldnames]

        rows = []
        for row in reader:
            normalized = {k.strip(): (v or "") for k, v in row.items()}
            rows.append(normalized)

        return rows, fieldnames


def write_invalid_csv(
    path: Path,
    invalid_rows: List[Dict[str, str]],
    fieldnames: List[str],
) -> None:
    out_fields = list(fieldnames)
    if "error_reason" not in out_fields:
        out_fields.append("error_reason")

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=out_fields)
        writer.writeheader()
        for row in invalid_rows:
            writer.writerow({k: row.get(k, "") for k in out_fields})
