import csv
from pathlib import Path
from typing import Dict, List, Tuple
from .constants import REQUIRED_HEADERS



def read_orders_csv(path: Path) -> Tuple[List[Dict[str, str]], List[str]]:
    if path.suffix.lower() != ".csv":
        raise ValueError(f"Unsupported file type for orders: {path.suffix or 'no extension'}. Expected .csv")
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path.resolve()}")

    with path.open("r", newline="", encoding="utf-8-sig") as f:
        content = f.read().strip()
        if not content:
            raise ValueError("CSV file is empty")

        f.seek(0)

        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("CSV file has no header row.")

        fieldnames = [h.strip() for h in reader.fieldnames]
        normalized_headers = [h.lower() for h in fieldnames]

        if len(set(normalized_headers)) != len(normalized_headers):
            raise ValueError("CSV header has duplicate columns.")

        missing = REQUIRED_HEADERS - set(normalized_headers)
        if missing:
            raise ValueError(f"CSV is missing required columns: {sorted(missing)}")

        rows = []
        for row in reader:
            if all((v is None or not str(v).strip()) for v in row.values()):
                continue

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
