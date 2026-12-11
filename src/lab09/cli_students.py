"""CLI-утилита над CSV-хранилищем студентов (ЛР9).

Подкоманды (argparse, см. ЛР6):
    add    --fio ... --birthdate ... --group ... --gpa ...
    list   [--sort fio|gpa]
    find   --q <подстрока>
    remove --fio ...
    update --fio ... [--gpa ...] [--group ...] [--birthdate ...]
    stats  — ★ аналитика по группе

Общий параметр ``--db`` — путь к хранилищу (по умолчанию
``data/lab09/students.csv``). Его можно указать и до подкоманды, и после неё.

Запуск из корня проекта::

    python -m src.lab09.cli_students list --sort gpa
"""

import argparse
import sys
from pathlib import Path

from src.lab08.models import format_student, student_from_dict
from src.lab09.group import (
    add_student,
    find_students,
    list_students,
    load_students,
    remove_student,
    stats,
    update_student,
)

# Хранилище по умолчанию — относительно корня проекта.
DEFAULT_DB = "data/lab09/students.csv"

# Поля, которые можно менять подкомандой update.
UPDATE_FIELDS = ("gpa", "group", "birthdate")


def add_db_argument(parser: argparse.ArgumentParser, *, suppress: bool) -> None:
    """Добавляет общий параметр ``--db`` в основной парсер или в подкоманду.

    ``suppress=True`` нужен для подкоманд: иначе их значение по умолчанию
    перетёрло бы путь, заданный до подкоманды (``--db ... list``).
    """
    parser.add_argument(
        "--db",
        default=argparse.SUPPRESS if suppress else DEFAULT_DB,
        metavar="PATH",
        help=f"путь к CSV-хранилищу (по умолчанию {DEFAULT_DB})",
    )


def print_students(students: list[dict]) -> None:
    """Печатает записи по одной на строку через ``format_student`` из ЛР8."""
    for student in students:
        print(format_student(student))


def find_by_fio(path, fio: str) -> dict | None:
    """Ищет запись по точному ФИО (без учёта регистра) для отчёта CLI."""
    key = fio.strip().casefold()
    for row in load_students(path):
        if row["fio"].casefold() == key:
            return row
    return None


def cmd_add(args: argparse.Namespace) -> int:
    """Подкоманда add: валидирует запись и добавляет её в хранилище."""
    # gpa приходит строкой — student_from_dict сам приведёт её к float
    # (и примет запятую как десятичный разделитель).
    student = student_from_dict(
        {
            "fio": args.fio,
            "birthdate": args.birthdate,
            "group": args.group,
            "gpa": args.gpa,
        }
    )
    add_student(args.db, student)
    print(f"Добавлен студент: {format_student(student)}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    """Подкоманда list: вывод всех записей, при необходимости с сортировкой."""
    students = list_students(args.db, sort_by=args.sort)
    if not students:
        print(f"Хранилище пусто: {args.db}")
        return 0
    print_students(students)
    print(f"Всего: {len(students)}")
    return 0


def cmd_find(args: argparse.Namespace) -> int:
    """Подкоманда find: поиск по подстроке в ФИО без учёта регистра."""
    found = find_students(args.db, args.q)
    if not found:
        print(f"Ничего не найдено по запросу {args.q!r}.")
        return 0
    print_students(found)
    print(f"Найдено: {len(found)}")
    return 0


def cmd_remove(args: argparse.Namespace) -> int:
    """Подкоманда remove: удаляет все записи с указанным ФИО."""
    removed = remove_student(args.db, args.fio)
    print(f"Удалено записей: {removed}")
    return 0


def cmd_update(args: argparse.Namespace) -> int:
    """Подкоманда update: меняет указанные поля первой подходящей записи."""
    fields = {
        name: getattr(args, name)
        for name in UPDATE_FIELDS
        if getattr(args, name) is not None
    }
    if not fields:
        raise ValueError(
            "update: укажите хотя бы одно поле (--gpa, --group или --birthdate)"
        )

    if not update_student(args.db, args.fio, **fields):
        print(f"Ошибка: студент с ФИО {args.fio!r} не найден", file=sys.stderr)
        return 1

    updated = find_by_fio(args.db, args.fio)
    print(f"Обновлена запись: {format_student(updated)}")
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    """Подкоманда stats: ★ аналитика по группе."""
    data = stats(args.db)
    if data["count"] == 0:
        print(f"Хранилище пусто: {args.db}")
        return 0

    print(f"Студентов: {data['count']}")
    print(
        f"GPA: min {data['min_gpa']:.2f}, max {data['max_gpa']:.2f}, "
        f"avg {data['avg_gpa']:.2f}"
    )
    print("По группам:")
    for group, count in data["groups"].items():
        print(f"  {group}: {count}")
    print(f"Топ-{len(data['top_5_students'])} по GPA:")
    for place, student in enumerate(data["top_5_students"], start=1):
        print(f"  {place}. {student['fio']} — {student['gpa']:.2f}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Собирает парсер с подкомандами add/list/find/remove/update/stats."""
    parser = argparse.ArgumentParser(
        prog="cli_students",
        description="CLI ЛР9: CRUD и аналитика над CSV-хранилищем студентов.",
    )
    add_db_argument(parser, suppress=False)
    subparsers = parser.add_subparsers(
        dest="command",
        metavar="{add,list,find,remove,update,stats}",
    )

    add_parser = subparsers.add_parser(
        "add",
        help="добавить студента",
        description="Добавляет запись Student в CSV-хранилище.",
    )
    add_db_argument(add_parser, suppress=True)
    add_parser.add_argument("--fio", required=True, help="ФИО одной строкой")
    add_parser.add_argument(
        "--birthdate", required=True, metavar="YYYY-MM-DD",
        help="дата рождения",
    )
    add_parser.add_argument("--group", required=True, help="учебная группа")
    add_parser.add_argument(
        "--gpa", required=True,
        help="средний балл, 0 <= gpa <= 5 (можно с запятой)",
    )
    add_parser.set_defaults(func=cmd_add)

    list_parser = subparsers.add_parser(
        "list",
        help="вывести всех студентов",
        description="Выводит все записи; --sort задаёт сортировку.",
    )
    add_db_argument(list_parser, suppress=True)
    list_parser.add_argument(
        "--sort", choices=("fio", "gpa"), default=None,
        help="сортировка: по ФИО или по gpa (по возрастанию)",
    )
    list_parser.set_defaults(func=cmd_list)

    find_parser = subparsers.add_parser(
        "find",
        help="найти по подстроке в ФИО",
        description="Ищет записи по подстроке в ФИО без учёта регистра.",
    )
    add_db_argument(find_parser, suppress=True)
    find_parser.add_argument(
        "--q", required=True, metavar="SUBSTR", help="подстрока для поиска",
    )
    find_parser.set_defaults(func=cmd_find)

    remove_parser = subparsers.add_parser(
        "remove",
        help="удалить по ФИО",
        description="Удаляет все записи с указанным ФИО.",
    )
    add_db_argument(remove_parser, suppress=True)
    remove_parser.add_argument("--fio", required=True, help="ФИО записи")
    remove_parser.set_defaults(func=cmd_remove)

    update_parser = subparsers.add_parser(
        "update",
        help="обновить поля записи",
        description="Меняет поля первой записи с указанным ФИО.",
    )
    add_db_argument(update_parser, suppress=True)
    update_parser.add_argument("--fio", required=True, help="ФИО записи")
    update_parser.add_argument("--gpa", default=None, help="новый средний балл")
    update_parser.add_argument("--group", default=None, help="новая группа")
    update_parser.add_argument(
        "--birthdate", default=None, metavar="YYYY-MM-DD",
        help="новая дата рождения",
    )
    update_parser.set_defaults(func=cmd_update)

    stats_parser = subparsers.add_parser(
        "stats",
        help="★ аналитика по группе",
        description="Печатает количество, min/max/avg GPA, группы и топ-5.",
    )
    add_db_argument(stats_parser, suppress=True)
    stats_parser.set_defaults(func=cmd_stats)

    return parser


def main(argv: list[str] | None = None) -> int:
    """Точка входа CLI. Возвращает код возврата процесса."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if not getattr(args, "func", None):
        parser.print_help()
        print(
            "\nОшибка: не указана подкоманда "
            "(add, list, find, remove, update или stats).",
            file=sys.stderr,
        )
        return 1

    try:
        return args.func(args)
    except FileNotFoundError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    except KeyError as error:
        # У KeyError в str() добавляются кавычки — берём исходный текст.
        print(f"Ошибка: {error.args[0] if error.args else error}", file=sys.stderr)
        return 1
    except ValueError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
