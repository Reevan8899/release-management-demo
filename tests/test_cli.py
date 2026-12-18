"""Пользовательские сценарии командной строки."""

import sys

import pytest

from app import __version__
from app.__main__ import main


def test_price(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["app", "5000", "--vip"])
    main()
    assert capsys.readouterr().out == "Скидка 10%\nК оплате 4500.00 руб.\n"


def test_invalid_order(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["app", "-1"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2
    assert "Сумма должна быть" in capsys.readouterr().err


def test_version(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["app", "--version"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 0
    assert capsys.readouterr().out.strip() == __version__
