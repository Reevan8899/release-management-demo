"""Готовит раздел журнала из коммитов и связанных задач GitHub."""

import argparse
import json
import re
import subprocess
from datetime import date
from pathlib import Path

TYPES = {
    "feat": "Added", "change": "Changed", "deprecate": "Deprecated",
    "remove": "Removed", "fix": "Fixed", "security": "Security",
}
SEMVER = re.compile(r"v(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2}")
SUBJECT = re.compile(
    r"([a-z]+)(?:\([-\w]+\))?(!?): (.+?)(?: \(#(\d+)\))?$"
)


def command(*args):
    """Вызывает инструменты без интерполяции командной оболочкой."""
    return subprocess.check_output(args, encoding="utf-8").strip()


def issue_title(number, data):
    """Читает заголовок Issue из API или из локального набора для проверки."""
    if data is None:
        raw = command("gh", "api", f"repos/{{owner}}/{{repo}}/issues/{number}")
        issue = json.loads(raw)
    else:
        issue = data[number]
    if "pull_request" in issue or issue.get("state") != "closed":
        raise ValueError(f"Нужна закрытая задача #{number}.")
    title = " ".join(issue["title"].split())
    return re.sub(r"([\\\[\]<>*_`])", r"\\\1", title)


def collect(subjects, data):
    """Группирует заметные пользователям изменения по типу коммита."""
    groups = {key: [] for key in TYPES.values()}
    for line in subjects:
        match = SUBJECT.fullmatch(line)
        if not match:
            continue
        kind, breaking, summary, number = match.groups()
        section = "Changed" if breaking else TYPES.get(kind)
        if not section:
            continue
        if number:
            title = issue_title(number, data)
            summary = f"{summary} (#{number} — {title})"
        if breaking:
            summary = f"Несовместимое изменение. {summary}"
        if summary not in groups[section]:
            groups[section].append(summary)
    return {key: values for key, values in groups.items() if values}


def update(text, tag, previous, day, groups):
    """Обновляет только выпуск и ссылки, сохраняя ранние версии."""
    if not all(SEMVER.fullmatch(t) for t in (tag, previous)):
        raise ValueError("Ожидается стабильный тег vMAJOR.MINOR.PATCH.")
    version = tag[1:]
    marker = f"## [{version}] - "
    if marker in text:
        return text
    if not groups:
        raise ValueError("Не найдены пользовательские изменения.")
    prefix, boundary, rest = text.partition("## [Unreleased]\n")
    if not boundary or not rest.lstrip().startswith(f"## [{previous[1:]}]"):
        raise ValueError("Проверьте Unreleased и порядок версий.")
    lines = [marker + date.fromisoformat(day).isoformat()]
    for category, items in groups.items():
        lines.extend(["", "### " + category, ""])
        lines.extend("- " + item for item in items)
    footer = "[Unreleased]: "
    body, sep, links = rest.partition(footer)
    link, _, earlier = links.partition("\n")
    base, part, suffix = link.partition("/compare/")
    if not sep or not part or suffix != f"{previous}...HEAD":
        raise ValueError("Неверная ссылка для Unreleased.")
    return (
        prefix + boundary + "\n" + "\n".join(lines) + "\n\n"
        + body.lstrip() + footer + f"{base}/compare/{tag}...HEAD\n"
        + f"[{version}]: {base}/compare/{previous}...{tag}\n" + earlier
    )


def main():
    """Проверяет версию, записывает журнал и краткое описание выпуска."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag")
    parser.add_argument("--issues-json", type=Path)
    parser.add_argument("--notes", type=Path)
    args = parser.parse_args()
    tag = args.tag
    if not SEMVER.fullmatch(tag):
        parser.error("Нужен тег vMAJOR.MINOR.PATCH")
    source = command("git", "show", f"{tag}:app/__init__.py")
    if f'__version__ = "{tag[1:]}"' not in source.splitlines():
        parser.error("Версия в коде не совпадает с тегом.")
    previous = command(
        "git", "describe", "--abbrev=0", "--match", "v[0-9]*", tag + "^"
    )
    day = command(
        "git", "tag", "--list", tag, "--format=%(taggerdate:short)"
    )
    data = None
    if args.issues_json:
        data = json.loads(args.issues_json.read_text(encoding="utf-8"))
    subjects = command(
        "git", "log", "--reverse", "--format=%s", f"{previous}..{tag}"
    )
    changes = collect(subjects.splitlines(), data)
    path = Path("CHANGELOG.md")
    text = path.read_text(encoding="utf-8")
    new = update(text, tag, previous, day, changes)
    if new != text:
        path.write_text(new, encoding="utf-8", newline="\n")
    if args.notes:
        notes = new.split(f"## [{tag[1:]}] - ", 1)[1]
        notes = notes.split("\n", 1)[1].split("\n## [", 1)[0].strip()
        args.notes.write_text(notes + "\n", encoding="utf-8")
    print(f"{previous} -> {tag}: {sum(map(len, changes.values()))}")


if __name__ == "__main__":
    main()
