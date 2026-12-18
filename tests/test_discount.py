"""Проверка порогов скидки и ошибок публичного API."""

import pytest

from app import calculate_discount


@pytest.mark.parametrize(
    ("amount", "expected"),
    [
        (0, 0), (4999.99, 0), (5000, 5), (9999.99, 5),
        (10000, 10), (19999.99, 10), (20000, 15), (10**9, 15),
    ],
)
@pytest.mark.parametrize("vip", [False, True])
def test_thresholds(amount, expected, vip):
    assert calculate_discount(amount, vip) == expected + (5 if vip else 0)


@pytest.mark.parametrize(
    "amount", [-0.01, float("inf"), float("-inf"), float("nan"), 10**9 + 1]
)
def test_invalid_amount(amount):
    with pytest.raises(ValueError):
        calculate_discount(amount)


@pytest.mark.parametrize("amount", [True, "1000", None])
def test_type(amount):
    with pytest.raises(TypeError):
        calculate_discount(amount)


def test_vip_flag():
    with pytest.raises(TypeError):
        calculate_discount(1, 1)


def test_default():
    assert calculate_discount(5000) == 5
