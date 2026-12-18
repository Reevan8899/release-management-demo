# Калькулятор скидок

[![Документация Sphinx](https://github.com/Reevan8899/release-management-demo/actions/workflows/pages.yml/badge.svg)](https://reevan8899.github.io/release-management-demo/)
[![Auto Release](https://github.com/Reevan8899/release-management-demo/actions/workflows/release.yml/badge.svg)](https://github.com/Reevan8899/release-management-demo/actions/workflows/release.yml)

Рассчитайте процент скидки и итоговую стоимость покупки в рублях. Библиотека работает на Python 3.12 без дополнительных пакетов.

```console
python -m app 5000 --vip
```

Скидка составит 10%, сумма к оплате — 4 500,00 ₽. Без флага `--vip` получится 5% и 4 750,00 ₽.

```python
from app import calculate_discount, calculate_total

print(calculate_discount(5000, True))  # 10
print(calculate_total(5000, True))     # 4500.00
```

## Правила

| Стоимость покупки, ₽ | Обычная скидка | Для VIP |
|---|---:|---:|
| До 5 000 | 0% | 5% |
| От 5 000 до 10 000, не включая 10 000 | 5% | 10% |
| От 10 000 до 20 000, не включая 20 000 | 10% | 15% |
| От 20 000 до 1 миллиарда включительно | 15% | 20% |

Функция `calculate_total` возвращает `Decimal`. Округление до копеек выполняется в конце по правилу ROUND_HALF_UP. Укажите конечную неотрицательную сумму не более миллиарда рублей.

## Сборка и тестирование

```console
python -m venv .venv
```

В Windows активируйте окружение через `.venv\Scripts\activate.bat` в cmd, в Linux или macOS выполните `source .venv/bin/activate`.

```console
python -m pip install -r requirements.txt -r docs/requirements.txt
python -m ruff check .
python -m pytest -q
python -m sphinx -W -b doctest docs docs/_build/doctest
python -m sphinx -W -b html docs docs/_build/html
```

Откройте `docs/_build/html/index.html`. При отправке изменений в `main` процесс Publish Sphinx публикует справочник на [GitHub Pages](https://reevan8899.github.io/release-management-demo/). Для первого развёртывания выберите GitHub Actions в Settings → Pages.

[История изменений](CHANGELOG.md) · [Как участвовать](CONTRIBUTING.md) · [Лицензия MIT](LICENSE)
