#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

from helpers import (
    is_blank,
    parse_positive_number,
    parse_date_yyyy_mm_dd,
    read_orders_csv,
    write_invalid_csv,
    ALLOWED_CURRENCIES,
    ALLOWED_STATUSES,
)


# -----------------------
# Paths / folders
# -----------------------

BASE_DIR = Path("data")
INPUT_DIR = BASE_DIR / "input_orders"
OUTPUT_DIR = BASE_DIR / "output_invalid_orders"

INPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

INPUT_FILE = INPUT_DIR / "orders.csv"
OUTPUT_FILE = OUTPUT_DIR / "invalid_orders.csv"


# -----------------------
# Validation logic
# -----------------------

def validate_rows(
    rows: List[Dict[str, str]]
) -> Tuple[List[Dict[str, str]], int, int]:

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

        # order_id
        if is_blank(order_id):
            errors.append("order_id is empty")
        elif id_counts.get(order_id, 0) > 1:
            errors.append("order_id is duplicated")

        # customer_id
        if is_blank(customer_id):
            errors.append("customer_id is empty")

        # amount
        ok_amount, reason_amount = parse_positive_number(amount_raw)
        if not ok_amount:
            errors.append(reason_amount)

        # currency
        if is_blank(currency):
            errors.append("currency is empty")
        elif currency not in ALLOWED_CURRENCIES:
            errors.append(f"currency must be one of {sorted(ALLOWED_CURRENCIES)}")

        # status
        if is_blank(status):
            errors.append("status is empty")
        elif status not in ALLOWED_STATUSES:
            errors.append(f"status must be one of {sorted(ALLOWED_STATUSES)}")

        # created_at
        ok_date, reason_date = parse_date_yyyy_mm_dd(created_at_raw)
        if not ok_date:
            errors.append(reason_date)

        if errors:
            out = dict(r)
            out["error_reason"] = ", ".join(errors)
            invalid_rows.append(out)
        else:
            valid_count += 1

    return invalid_rows, valid_count, len(invalid_rows)


# -----------------------
# Entry point
# -----------------------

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
