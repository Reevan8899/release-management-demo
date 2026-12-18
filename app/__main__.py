"""Команда для демонстрации расчёта скидки."""

from argparse import ArgumentParser

from app import __version__, calculate_discount, calculate_total


def main() -> None:
    """Читает параметры заказа и выводит результат."""
    parser = ArgumentParser(description="Скидка на заказ в рублях")
    parser.add_argument("amount", type=float, help="Сумма заказа")
    parser.add_argument("--vip", action="store_true", help="Статус VIP")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args()
    try:
        rate = calculate_discount(args.amount, args.vip)
    except ValueError as exc:
        parser.error(str(exc))
    print(f"Скидка {rate}%")
    total = calculate_total(args.amount, args.vip)
    print(f"К оплате {total:.2f} руб.")


if __name__ == "__main__":
    main()
