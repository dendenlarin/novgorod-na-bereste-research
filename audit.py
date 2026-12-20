"""Срез редакционных связей. Python 3.10+, стандартная библиотека."""
import argparse
import csv
import hashlib
from pathlib import Path

SOURCE_SHA256 = "805e94bae97fc9fd03107a29cb74c5e501dccd0126bfb1a79fd10d5dc866e8b1"
TABLE = Path(__file__).with_name("links.csv")
FIELDS = ("история", "от", "отношение", "к", "номер", "статус", "источник")


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return [tuple(row[k] for k in FIELDS) for row in csv.DictReader(stream)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Сверить с connections.csv")
    parser.add_argument("--story", help="Название истории, например Максим")
    args = parser.parse_args()
    rows = read(TABLE)
    if not rows:
        parser.error("В таблице нет связей.")
    if args.source and hashlib.sha256(args.source.read_bytes()).hexdigest() != SOURCE_SHA256:
        parser.error("SHA-256 не совпадает с версией из METHOD.md.")
    if args.source and rows != read(args.source):
        parser.error("Срез отличается от источника. Сверьте версию и порядок строк.")
    for i, row in enumerate(rows, 2):
        *_, number, status, url = row
        if not all(row) or status not in {"факт", "гипотеза"} or url != (
            "https://gramoty.ru/birchbark/document/show/novgorod/" + number + "/"
        ):
            parser.error(f"Проверьте строку {i}")
    if args.story:
        rows = [r for r in rows if r[0] == args.story]
        if not rows:
            parser.error("Нет такой истории")
    facts = [r for r in rows if r[5] == "факт"]
    print(f"Историй {len({r[0] for r in rows})}, связей {len(rows)}, гипотез {len(rows)-len(facts)}")
    print(f"Номеров {len({r[4] for r in rows})}, без гипотез {len({r[4] for r in facts})}")
    for story, a, action, b, number, status, url in rows:
        if args.story or status == "гипотеза":
            print(f"{story} · № {number} · {a} → {action} → {b} ({status}) {url}")


if __name__ == "__main__":
    main()
