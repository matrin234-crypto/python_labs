import random
import timeit
from pathlib import Path

from src.lab04.io_txt_csv import write_csv
from src.lab07.search import binary_search, linear_search, two_sum_brute, two_sum_fast
from src.lab07.sorting import bubble_sort, insertion_sort, selection_sort

SEED = 42
BENCH_CSV = Path("data/lab07/bench.csv")
HEADER = ("task", "n", "impl", "seconds")

SORT_SIZES = (1_000, 10_000, 100_000)
# Квадратичные сортировки на 10^5 в Python — это порядка 10^10 шагов (часы),
# поэтому на этом объёме они не запускаются и помечаются в таблице как «> 60 с».
QUADRATIC_MAX_N = 10_000

SEARCH_N = 100_000
SEARCH_QUERIES = 10_000

TWO_SUM_SIZES = (1_000, 10_000)


def measure(call, number=1):
    """Один замер через timeit; возвращает время одного запуска в секундах."""
    return timeit.timeit(call, number=number) / number


def make_numbers(n, rng):
    return [rng.randint(-10 ** 6, 10 ** 6) for _ in range(n)]


def bench_sorts():
    """Три свои сортировки против sorted на ОДНИХ И ТЕХ ЖЕ данных."""
    rows = []
    for n in SORT_SIZES:
        rng = random.Random(SEED + n)
        data = make_numbers(n, rng)

        rows.append(("sort", n, "sorted", measure(lambda: sorted(data))))

        if n <= QUADRATIC_MAX_N:
            for fn in (bubble_sort, insertion_sort, selection_sort):
                rows.append(("sort", n, fn.__name__.replace("_sort", ""),
                             measure(lambda: fn(data))))
        else:
            for fn in (bubble_sort, insertion_sort, selection_sort):
                # Замер не проводился: часы работы. В CSV такая строка не попадает.
                rows.append(("sort", n, fn.__name__.replace("_sort", ""), None))
    return rows


def bench_search():
    """Линейный против бинарного поиска: 10 000 запросов к списку из 100 000."""
    n = SEARCH_N
    rng = random.Random(SEED + n)
    data = make_numbers(n, rng)
    queries = [rng.randint(-10 ** 6, 10 ** 6) for _ in range(SEARCH_QUERIES)]

    sorted_data = sorted(data)

    # Сортируем ОДИН раз и выносим это время отдельной строкой:
    # без неё сравнение бинарного поиска с линейным было бы нечестным.
    t_sort = measure(lambda: sorted(data))
    t_linear = measure(lambda: [linear_search(data, x) for x in queries])
    t_binary = measure(lambda: [binary_search(sorted_data, x) for x in queries])

    return [
        ("search", n, "sorted (подготовка)", t_sort),
        ("search", n, "linear", t_linear),
        ("search", n, "sort+linear", t_sort + t_linear),
        ("search", n, "binary", t_binary),
        ("search", n, "sort+binary", t_sort + t_binary),
    ]


def bench_two_sum():
    """two_sum_brute против two_sum_fast; target гарантированно существует."""
    rows = []
    for n in TWO_SUM_SIZES:
        rng = random.Random(SEED + n)
        # Широкий диапазон, чтобы посторонних пар с той же суммой почти не было.
        nums = [rng.randint(-10 ** 9, 10 ** 9) for _ in range(n)]
        # Пара (n-2, n-1) существует всегда. Перебор пар дойдёт до неё в самом конце,
        # поэтому замер честно показывает худший случай для brute.
        target = nums[-2] + nums[-1]

        rows.append(("two_sum", n, "brute", measure(lambda: two_sum_brute(nums, target))))
        rows.append(("two_sum", n, "fast", measure(lambda: two_sum_fast(nums, target))))
    return rows


def format_seconds(seconds):
    """Человекочитаемое время: пропущенный замер — «> 60 с»."""
    if seconds is None:
        return "> 60 с"
    if seconds >= 1:
        return f"{seconds:.3f}"
    if seconds >= 0.001:
        return f"{seconds:.4f}"
    return f"{seconds:.6f}"


def print_table(rows):
    """Таблица в консоль с выравниванием по ширине колонок (f-строки из Л1)."""
    header = ("task", "n", "impl", "seconds")
    table = [(task, str(n), impl, format_seconds(seconds))
             for task, n, impl, seconds in rows]

    widths = [len(cell) for cell in header]
    for row in table:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(cell))

    separator = "  ".join("-" * width for width in widths)
    print("  ".join(cell.ljust(widths[i]) for i, cell in enumerate(header)))
    print(separator)
    for row in table:
        print("  ".join(cell.ljust(widths[i]) for i, cell in enumerate(row)))


def main():
    rows = []

    print("ЛР7 — бенчмарк поиска и сортировок\n", flush=True)

    print(f"Сортировки (n = {', '.join(str(n) for n in SORT_SIZES)})…", flush=True)
    rows += bench_sorts()

    print(f"Поиск ({SEARCH_QUERIES} запросов к списку из {SEARCH_N})…", flush=True)
    rows += bench_search()

    print(f"Two Sum (n = {', '.join(str(n) for n in TWO_SUM_SIZES)})…\n", flush=True)
    rows += bench_two_sum()

    print_table(rows)

    # В CSV пишем только реальные замеры: пропущенные строки — не измерения.
    csv_rows = [(task, n, impl, round(seconds, 6))
                for task, n, impl, seconds in rows if seconds is not None]
    write_csv(csv_rows, BENCH_CSV, header=HEADER)
    print(f"\nТаблица сохранена: {BENCH_CSV}  ({len(csv_rows)} строк)")
    print(f"Квадратичные сортировки на n = {SORT_SIZES[-1]} не запускались: "
          f"это часы работы, в таблице стоит «> 60 с».")



if __name__ == "__main__":
    main()
