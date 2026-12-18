"""Денежные расчёты и совместимость с первой версией."""

from decimal import Decimal

import pytest

from app import calculate_discount, calculate_total


@pytest.mark.parametrize(
    ("amount", "vip", "expected"),
    [
        (0, False, "0.00"),
        (0.10, True, "0.10"),
        (0.30, True, "0.29"),
        (4999.99, False, "4999.99"),
        (5000, True, "4500.00"),
        (10000, False, "9000.00"),
        (20000, True, "16000.00"),
        (1_000_000_000, True, "800000000.00"),
    ],
)
def test_total(amount, vip, expected):
    value = calculate_total(amount, vip)
    assert isinstance(value, Decimal)
    assert str(value) == expected


def test_default_and_original_api():
    assert calculate_total(5000) == Decimal("4750.00")
    assert calculate_discount(5000, True) == 10


def test_reject_negative():
    with pytest.raises(ValueError):
        calculate_total(-1)


def test_reject_flag():
    with pytest.raises(TypeError):
        calculate_total(100, "yes")
