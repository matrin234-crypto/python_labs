import random

from src.lab07.search import binary_search, linear_search, two_sum_brute, two_sum_fast
from src.lab07.sorting import bubble_sort, insertion_sort, selection_sort

# Счётчик выполненных сравнений с эталоном — чтобы в конце напечатать «OK: N проверок».
_checks = 0


def _assert(condition, message):
    """assert с подсчётом: каждая проверка увеличивает общий счётчик."""
    global _checks
    _checks += 1
    assert condition, message


def check_sorting(fn, trials=100):
    """Сравнивает fn(nums) со sorted(nums) на случайных данных.

    Дополнительно проверяет, что исходный список не изменился.
    При расхождении — AssertionError с данными, на которых разошлось.
    """
    for _ in range(trials):
        n = random.randint(0, 50)
        nums = [random.randint(-100, 100) for _ in range(n)]
        original = list(nums)
        result = fn(nums)
        _assert(result == sorted(nums),
                f"{fn.__name__} ошиблась на {nums}: {result}")
        _assert(nums == original,
                f"{fn.__name__} изменила исходный список: было {original}, стало {nums}")


def check_search():
    """Сравнивает linear_search и binary_search с list.index на случайных данных."""
    # Линейный поиск — на произвольных (неотсортированных) списках.
    for _ in range(100):
        n = random.randint(0, 50)
        nums = [random.randint(-20, 20) for _ in range(n)]
        x = random.randint(-25, 25)
        expected = nums.index(x) if x in nums else -1
        got = linear_search(nums, x)
        _assert(got == expected,
                f"linear_search({nums}, {x}) = {got}, ожидалось {expected}")

    # Бинарный поиск — только на отсортированных списках, с дубликатами,
    # без искомого элемента и по крайним элементам.
    for _ in range(100):
        n = random.randint(0, 50)
        nums = sorted(random.randint(-100, 100) for _ in range(n))
        queries = [random.randint(-110, 110) for _ in range(5)]
        if nums:
            queries.extend([nums[0], nums[-1], nums[len(nums) // 2]])
        for x in queries:
            expected = nums.index(x) if x in nums else -1
            got = binary_search(nums, x)
            _assert(got == expected,
                    f"binary_search({nums}, {x}) = {got}, ожидалось {expected}")


def check_two_sum(trials=100):
    """Сравнивает two_sum_brute и two_sum_fast между собой и с эталонным перебором."""
    for _ in range(trials):
        n = random.randint(0, 30)
        nums = [random.randint(-50, 50) for _ in range(n)]
        target = random.randint(-100, 100)

        # Эталон: есть ли вообще хоть одна подходящая пара.
        reference = None
        for i in range(n - 1):
            for j in range(i + 1, n):
                if nums[i] + nums[j] == target:
                    reference = (i, j)
                    break
            if reference is not None:
                break

        brute = two_sum_brute(nums, target)
        fast = two_sum_fast(nums, target)

        _assert((brute is None) == (reference is None),
                f"two_sum_brute({nums}, {target}) = {brute}, эталон = {reference}")
        _assert((fast is None) == (reference is None),
                f"two_sum_fast({nums}, {target}) = {fast}, эталон = {reference}")

        for name, pair in (("two_sum_brute", brute), ("two_sum_fast", fast)):
            if pair is not None:
                i, j = pair
                _assert(0 <= i < j < n,
                        f"{name}({nums}, {target}) вернула неверные индексы {pair}")
                _assert(nums[i] + nums[j] == target,
                        f"{name}({nums}, {target}) вернула {pair}, "
                        f"но сумма {nums[i]} + {nums[j]} != {target}")


if __name__ == "__main__":
    random.seed(42)
    for fn in (bubble_sort, insertion_sort, selection_sort):
        check_sorting(fn)
    check_search()
    check_two_sum()
    print(f"OK: {_checks} проверок")
