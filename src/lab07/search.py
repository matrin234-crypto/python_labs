def linear_search(nums, x):
    """Индекс первого вхождения x или -1.

    linear_search([4, 2, 7, 2], 2) -> 1
    linear_search([4, 2, 7, 2], 9) -> -1
    linear_search([], 1) -> -1
    """
    # Перебираем список слева направо: первый совпавший индекс и есть ответ.
    for index, value in enumerate(nums):
        if value == x:
            return index
    return -1


def binary_search(sorted_nums, x):
    """Индекс первого вхождения x в отсортированном по возрастанию списке или -1.
    На неотсортированном списке результат не определён.

    binary_search([1, 3, 5, 7], 5) -> 2
    binary_search([1, 3, 5, 7], 4) -> -1
    binary_search([5], 5) -> 0
    binary_search([], 5) -> -1
    """
    # Ищем не «любое», а левую границу: первую позицию, где значение >= x.
    # Так результат совпадает с list.index, и его можно честно сравнивать с эталоном.
    lo, hi = 0, len(sorted_nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if sorted_nums[mid] < x:
            lo = mid + 1
        else:
            hi = mid - 1
    if lo < len(sorted_nums) and sorted_nums[lo] == x:
        return lo
    return -1


def two_sum_brute(nums, target):
    """Пара индексов (i, j), i < j, nums[i] + nums[j] == target, или None.

    two_sum_brute([2, 7, 11, 15], 9) -> (0, 1)
    two_sum_brute([1, 2], 10) -> None
    """
    # Перебор всех пар: O(n^2) сравнений, зато без дополнительной памяти.
    n = len(nums)
    for i in range(n - 1):
        for j in range(i + 1, n):
            if nums[i] + nums[j] == target:
                return (i, j)
    return None


def two_sum_fast(nums, target):
    """То же, что two_sum_brute, но за один проход со словарём.

    two_sum_fast([2, 7, 11, 15], 9) -> (0, 1)
    two_sum_fast([1, 2], 10) -> None
    """
    # Для каждого x проверяем, встречался ли уже target - x.
    # Словарь хранит «значение -> индекс», поиск по ключу не перебирает элементы.
    seen = {}
    for index, value in enumerate(nums):
        complement = target - value
        if complement in seen:
            return (seen[complement], index)
        seen[value] = index
    return None


if __name__ == '__main__':
    # Небольшая демонстрация работы функций на примерах из docstring.
    print("linear_search([4, 2, 7, 2], 2) =", linear_search([4, 2, 7, 2], 2))
    print("linear_search([4, 2, 7, 2], 9) =", linear_search([4, 2, 7, 2], 9))
    print("binary_search([1, 3, 5, 7], 5) =", binary_search([1, 3, 5, 7], 5))
    print("binary_search([1, 3, 5, 7], 4) =", binary_search([1, 3, 5, 7], 4))
    print("two_sum_brute([2, 7, 11, 15], 9) =", two_sum_brute([2, 7, 11, 15], 9))
    print("two_sum_fast([2, 7, 11, 15], 9) =", two_sum_fast([2, 7, 11, 15], 9))
    print("two_sum_fast([1, 2], 10) =", two_sum_fast([1, 2], 10))
