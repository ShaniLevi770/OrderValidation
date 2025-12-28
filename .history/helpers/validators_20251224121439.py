from decimal import Decimal, InvalidOperation
from datetime import date, datetime

def is_blank(value: str | None) -> bool:
    return value is None or value.strip() == ""

def parse_positive_number(raw: str) -> tuple[bool, str]:
    if is_blank(raw):
        return False, "amount is empty"
    try:
        num = Decimal(raw.strip())
    except (InvalidOperation, ValueError):
        return False, "amount is not numeric"
    if num <= 0:
        return False, "amount must be greater than 0"
    return True, ""

def parse_date_yyyy_mm_dd(raw: str) -> tuple[bool, str]:
    if is_blank(raw):
        return False, "created_at is empty"
    try:
        dt = datetime.strptime(raw.strip(), "%Y-%m-%d").date()
    except ValueError:
        return False, "created_at is not in YYYY-MM-DD format"
    if dt > date.today():
        return False, "created_at is a future date"
    return True, ""
