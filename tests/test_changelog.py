"""Тесты генератора журнала без доступа к сети."""

import pytest

from scripts.changelog import collect, update

BASE = (
    "# История\n\n## [Unreleased]\n\n## [1.0.0] - 2026-01-10\n"
    "\n### Added\n\n- Пример\n\n"
    "[Unreleased]: https://example.org/compare/v1.0.0...HEAD\n"
    "[1.0.0]: https://example.org/releases/tag/v1.0.0\n"
)
SAMPLE = {"1": {"title": "Сумма заказа", "state": "closed"}}


def test_groups_from_issues():
    groups = collect(
        ["feat(api): Цена (#1)", "fix: Сумма", "chore: Версия",
         "feat!: Новый параметр", "docs: Примеры", "fix: Сумма"],
        SAMPLE,
    )
    assert groups == {
        "Added": ["Цена (#1 — Сумма заказа)"],
        "Fixed": ["Сумма"],
        "Changed": ["Несовместимое изменение. Новый параметр"],
    }


@pytest.mark.parametrize("kind", ["open", "pull_request"])
def test_issue_validation(kind):
    issue = {"title": "Сообщение", "state": "closed"}
    if kind == "open":
        issue["state"] = "open"
    else:
        issue["pull_request"] = {}
    with pytest.raises(ValueError):
        collect(["feat: Итог (#2)"], {"2": issue})


def test_update_and_repeat():
    args = ("v1.1.0", "v1.0.0", "2026-01-12", {"Fixed": ["Исправление"]})
    text = update(BASE, *args)
    assert update(text, *args) == text
    assert "## [1.1.0] - 2026-01-12\n\n### Fixed" in text
    assert "compare/v1.1.0...HEAD" in text
    assert "compare/v1.0.0...v1.1.0" in text
    assert "[1.0.0]: https://example.org/releases/tag/v1.0.0" in text


@pytest.mark.parametrize("tag", ["v1.01.0", "1.1.0", "v1.0", "v1.2.3-rc"])
def test_reject_nonstable_tags(tag):
    with pytest.raises(ValueError):
        update(BASE, tag, "v1.0.0", "2026-01-12", {"Added": ["Пример"]})


def test_manual_entries_are_protected():
    with pytest.raises(ValueError):
        update(
            BASE.replace("[Unreleased]\n", "[Unreleased]\n- Вручную\n"),
            "v1.1.0", "v1.0.0", "2026-01-12", {"Added": ["Пример"]},
        )
