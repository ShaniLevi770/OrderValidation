import pytest

# IMPORT the function under test
from validate_orders import validate_rows


def test_row_with_multiple_errors():
    rows = [
        {
            "order_id": "",
            "customer_id": "",
            "amount": "-5",
            "currency": "XXX",
            "status": "BAD",
            "created_at": "2999-01-01",
        }
    ]

    invalid_rows, valid_count, invalid_count = validate_rows(rows)

    assert valid_count == 0
    assert invalid_count == 1

    error_reason = invalid_rows[0]["error_reason"]

    assert "order_id is empty" in error_reason
    assert "customer_id is empty" in error_reason
    assert "amount must be greater than 0" in error_reason
    assert "currency must be one of" in error_reason
    assert "status must be one of" in error_reason
    assert "created_at is a future date" in error_reason
