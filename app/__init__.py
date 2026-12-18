"""Скидки интернет-магазина. Все суммы заданы в рублях."""

from decimal import Decimal
from math import isfinite

__version__ = "1.0.0"


def _amount(amount: int | float) -> Decimal:
    if type(amount) not in (int, float):
        raise TypeError("Укажите сумму числом.")
    if isinstance(amount, float) and not isfinite(amount):
        raise ValueError("Сумма должна быть конечной.")
    if not 0 <= amount <= 1_000_000_000:
        raise ValueError("Сумма должна быть от 0 до 1 000 000 000 рублей.")
    return Decimal(str(amount))


def calculate_discount(amount: int | float, is_vip: bool = False) -> int:
    """Возвращает процент скидки до округления суммы заказа.

    От 5 000 рублей действует скидка 5%, от 10 000 — 10%, от 20 000 — 15%.
    Для VIP-клиента к ставке добавляются 5 процентных пунктов.

    Args:
        amount: Стоимость заказа в рублях от 0 до 1 000 000 000.
        is_vip: Есть ли у покупателя статус VIP.

    Returns:
        Целое число от 0 до 20.

    Raises:
        TypeError: Тип суммы или признака VIP неверен.
        ValueError: Сумма вне диапазона или не является конечным числом.

    Example:
        >>> calculate_discount(5000, True)
        10
        >>> calculate_discount(4999.99)
        0
    """
    value = _amount(amount)
    if type(is_vip) is not bool:
        raise TypeError("Статус VIP должен быть логическим значением.")
    rate = 5 * sum(value >= level for level in (5000, 10000, 20000))
    return rate + (5 if is_vip else 0)
