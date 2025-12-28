#!/usr/bin/env python3
"""
CSV Validation: orders.csv -> invalid_orders.csv + stdout summary

Rules:
- order_id: required, unique
- customer_id: required
- amount: numeric, > 0
- currency: one of ["USD","EUR","ILS"]
- status: one of ["NEW","PAID","CANCELLED"]
- created_at: valid YYYY-MM-DD and not in the future
- Output invalid_orders.csv with extra column: error_reason
"""

from __future__ import annotations

import csv
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Dict, List, Tuple


ALLOWED_CURRENCIES = {"USD", "EUR", "ILS"}
ALLOWED_STATUSES = {"NEW", "PAID", "CANCELLED"}

INPUT_FILE = Path("data/input_orders.csv")

BASE_DIR = Path("data")
INPUT_DIR = BASE_DIR / "input_oreders"
OUTPUT_DIR = BASE_DIR / "output_orders"

INPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

INPUT_FILE = INPUT_DIR / "orders.csv"
OUTPUT_FILE = OUTPUT_DIR / "invalid_orders.csv"



def _is_blank(value: str | None) -> bool:
    return value is None or value.strip() == ""


def _parse_positive_number(raw: str) -> Tuple[bool, str]:
    """
    Returns (ok, reason_if_bad).
    Accepts integers/decimals. Rejects non-numeric and <= 0.
    """
    if _is_blank(raw):
        return False, "amount is empty"
    try:
        # Decimal is safer than float for currency-like values
        num = Decimal(raw.strip())
    except (InvalidOperation, ValueError):
        return False, "amount is not numeric"
    if num <= 0:
        return False, "amount must be greater than 0"
    return True, ""


def _parse_date_yyyy_mm_dd(raw: str) -> Tuple[bool, str]:
    """
    Returns (ok, reason_if_bad). Checks format and not in the future.
    """
    if _is_blank(raw):
        return False, "created_at is empty"
    try:
        dt = datetime.strptime(raw.strip(), "%Y-%m-%d").date()
    except ValueError:
        return False, "created_at is not in YYYY-MM-DD format"
    if dt > date.today():
        return False, "created_at is a future date"
    return True, ""


def validate_rows(rows: List[Dict[str, str]]) -> Tuple[List[Dict[str, str]], int, int]:
    """
    Validates rows and returns:
      - invalid rows with error_reason added
      - valid_count
      - invalid_count
    """
    # Count order_id occurrences for duplicate detection
    id_counts: Dict[str, int] = {}
    for r in rows:
        oid = (r.get("order_id") or "").strip()
        if oid:
            id_counts[oid] = id_counts.get(oid, 0) + 1

    invalid_rows: List[Dict[str, str]] = []
    valid_count = 0

    for r in rows:
        errors: List[str] = []

        order_id = (r.get("order_id") or "").strip()
        customer_id = (r.get("customer_id") or "").strip()
        amount_raw = r.get("amount") or ""
        currency = (r.get("currency") or "").strip()
        status = (r.get("status") or "").strip()
        created_at_raw = r.get("created_at") or ""

        # order_id required + unique
        if _is_blank(order_id):
            errors.append("order_id is empty")
        else:
            if id_counts.get(order_id, 0) > 1:
                errors.append("order_id is duplicated")

        # customer_id required
        if _is_blank(customer_id):
            errors.append("customer_id is empty")

        # amount numeric + > 0
        ok_amount, reason_amount = _parse_positive_number(amount_raw)
        if not ok_amount:
            errors.append(reason_amount)

        # currency allowed
        if _is_blank(currency):
            errors.append("currency is empty")
        elif currency not in ALLOWED_CURRENCIES:
            errors.append(f"currency must be one of {sorted(ALLOWED_CURRENCIES)}")

        # status allowed
        if _is_blank(status):
            errors.append("status is empty")
        elif status not in ALLOWED_STATUSES:
            errors.append(f"status must be one of {sorted(ALLOWED_STATUSES)}")

        # created_at valid + not future
        ok_date, reason_date = _parse_date_yyyy_mm_dd(created_at_raw)
        if not ok_date:
            errors.append(reason_date)

        if errors:
            out = dict(r)  # keep original columns
            out["error_reason"] = ", ".join(errors)
            invalid_rows.append(out)
        else:
            valid_count += 1

    return invalid_rows, valid_count, len(invalid_rows)


def read_orders_csv(path: Path) -> Tuple[List[Dict[str, str]], List[str]]:
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path.resolve()}")

    with path.open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("CSV file has no header row.")
        fieldnames = [h.strip() for h in reader.fieldnames]
        rows = []
        for row in reader:
            # Normalize keys to expected fieldnames
            normalized = {k.strip(): (v if v is not None else "") for k, v in row.items()}
            rows.append(normalized)
        return rows, fieldnames


def write_invalid_csv(path: Path, invalid_rows: List[Dict[str, str]], fieldnames: List[str]) -> None:
    out_fields = list(fieldnames)
    if "error_reason" not in out_fields:
        out_fields.append("error_reason")

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=out_fields)
        writer.writeheader()
        for r in invalid_rows:
            # Ensure all output keys exist
            writer.writerow({k: r.get(k, "") for k in out_fields})


def main() -> None:
    rows, fieldnames = read_orders_csv(INPUT_FILE)
    total = len(rows)

    invalid_rows, valid_count, invalid_count = validate_rows(rows)
    write_invalid_csv(OUTPUT_FILE, invalid_rows, fieldnames)

    print(f"Total number of orders: {total}")
    print(f"Number of valid orders: {valid_count}")
    print(f"Number of invalid orders: {invalid_count}")
    print(f"Invalid orders written to: {OUTPUT_FILE.resolve()}")


if __name__ == "__main__":
    main()
