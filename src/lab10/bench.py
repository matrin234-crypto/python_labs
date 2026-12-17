"""Бенчмарки структур данных через ``timeit`` (ЛР10).

Сравниваются:

* очередь: ``n`` раз ``list.pop(0)`` против ``n`` раз ``deque.popleft()``;
* вставка в начало: ``n`` раз ``list.insert(0, x)`` против ``n`` раз
  ``head = ll_prepend(head, x)``.

Для каждого ``n`` печатается таблица «операция, n, list, deque/ll,
во сколько раз», а результат сохраняется в ``data/lab10/bench.csv``
функцией ``write_csv`` из ЛР4.

Запуск из корня проекта::

    python -m src.lab10.bench

Внутри ``timeit`` используется строка-``setup``: контейнер создаётся один
раз до серии из ``number=n`` операций — ровно как в задании.
"""

import timeit
from pathlib import Path

from src.lab04.io_txt_csv import write_csv
from src.lab10.linked_list import ll_prepend

BENCH_CSV = Path("data/lab10/bench.csv")
HEADER = ("operation", "n", "list", "deque_or_ll", "ratio")

SIZES = (10_000, 100_000)

QUEUE_OP = "queue: pop(0)"
PREPEND_OP = "prepend: insert(0)"


def measure(stmt: str, setup: str, number: int) -> float:
    """Суммарное время ``number`` выполнений ``stmt`` в секундах.

    ``setup`` выполняется один раз и создаёт контейнер в том же
    пространстве имён, что и ``stmt`` (поэтому ``head = ll_prepend(...)``
    видит результат предыдущего шага).
    """
    return timeit.timeit(stmt, setup=setup, number=number)


def bench_queue(n: int) -> tuple[float, float]:
    """n × ``list.pop(0)`` против n × ``deque.popleft()``.

    Возвращает ``(время list, время deque)`` в секундах.
    """
    t_list = measure("lst.pop(0)", f"lst = list(range({n}))", number=n)
    t_deque = measure(
        "dq.popleft()",
        f"from collections import deque; dq = deque(range({n}))",
        number=n,
    )
    return t_list, t_deque


def bench_prepend(n: int) -> tuple[float, float]:
    """n × ``list.insert(0, x)`` против n × ``ll_prepend``.

    Возвращает ``(время list, время ll)`` в секундах.
    """
    t_list = measure("lst.insert(0, 0)", "lst = []", number=n)
    t_ll = measure(
        "head = ll_prepend(head, 0)",
        "from src.lab10.linked_list import ll_prepend; head = None",
        number=n,
    )
    return t_list, t_ll


def ratio(faster: float, slower: float) -> float:
    """Во сколько раз ``slower`` медленнее ``faster`` (защита от нуля)."""
    return slower / faster if faster else float("inf")


def format_seconds(seconds: float) -> str:
    """Человекочитаемое время с нужным числом знаков после запятой."""
    if seconds >= 1:
        return f"{seconds:.3f}"
    if seconds >= 0.001:
        return f"{seconds:.4f}"
    return f"{seconds:.6f}"


def print_table(rows: list[tuple[str, int, float, float, float]]) -> None:
    """Печатает таблицу с выравниванием по ширине колонок."""
    header = ("операция", "n", "list, с", "deque/ll, с", "во сколько раз")
    table = [
        (
            operation,
            str(n),
            format_seconds(t_list),
            format_seconds(t_fast),
            f"{r:.1f}×",
        )
        for operation, n, t_list, t_fast, r in rows
    ]

    widths = [len(cell) for cell in header]
    for row in table:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(cell))

    print("  ".join(cell.ljust(widths[i]) for i, cell in enumerate(header)))
    print("  ".join("-" * width for width in widths))
    for row in table:
        print("  ".join(cell.ljust(widths[i]) for i, cell in enumerate(row)))


def main() -> None:
    rows = []

    print("ЛР10 — бенчмарк очереди и вставки в начало\n", flush=True)

    for n in SIZES:
        print(f"n = {n}…", flush=True)

        t_list, t_deque = bench_queue(n)
        rows.append((QUEUE_OP, n, t_list, t_deque, ratio(t_deque, t_list)))

        t_list, t_ll = bench_prepend(n)
        rows.append((PREPEND_OP, n, t_list, t_ll, ratio(t_ll, t_list)))

    print()
    print_table(rows)

    csv_rows = [
        (operation, n, round(t_list, 6), round(t_fast, 6), round(r, 3))
        for operation, n, t_list, t_fast, r in rows
    ]
    write_csv(csv_rows, BENCH_CSV, header=HEADER)
    print(f"\nТаблица сохранена: {BENCH_CSV}  ({len(csv_rows)} строк)")


if __name__ == '__main__':
    main()
