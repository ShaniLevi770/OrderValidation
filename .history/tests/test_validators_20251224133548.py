import pytest
from helpers.validators import parse_positive_number

def test_valid_amount():
    ok, msg = parse_positive_number("100")
    assert ok is True
    assert msg == ""

def test_empty_amount():
    ok, msg = parse_positive_number("")
    assert ok is False
    assert msg == "amount is empty"

def test_negative_amount():
    ok, msg = parse_positive_number("-5")
    assert ok is False
    assert msg == "amount must be greater than 0"

def test_non_numeric_amount():
    ok, msg = parse_positive_number("abc")
    assert ok is False
    assert msg == "amount is not numeric"
