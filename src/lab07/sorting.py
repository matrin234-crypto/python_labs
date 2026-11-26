def bubble_sort(nums):
    """Новый список, отсортированный по возрастанию. Исходный не меняется.

    bubble_sort([3, 1, 2]) -> [1, 2, 3]
    bubble_sort([2, 2, 1]) -> [1, 2, 2]
    bubble_sort([]) -> []
    """
    # Копия: nums2 = nums дал бы вторую ссылку на тот же список (Л3).
    result = list(nums)
    n = len(result)
    # После каждого прохода хвост длины end уже отсортирован.
    for end in range(n - 1, 0, -1):
        for i in range(end):
            if result[i] > result[i + 1]:
                result[i], result[i + 1] = result[i + 1], result[i]
    return result


def insertion_sort(nums):
    """Тот же контракт, что у bubble_sort.

    insertion_sort([3, 1, 2]) -> [1, 2, 3]
    insertion_sort([2, 2, 1]) -> [1, 2, 2]
    insertion_sort([]) -> []
    """
    result = list(nums)
    for i in range(1, len(result)):
        value = result[i]
        j = i - 1
        # Сдвигаем вправо всё, что больше value, и вставляем value на освободившееся место.
        while j >= 0 and result[j] > value:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = value
    return result


def selection_sort(nums):
    """Тот же контракт, что у bubble_sort.

    selection_sort([3, 1, 2]) -> [1, 2, 3]
    selection_sort([2, 2, 1]) -> [1, 2, 2]
    selection_sort([]) -> []
    """
    result = list(nums)
    n = len(result)
    for i in range(n - 1):
        # Ищем минимум в неотсортированной части result[i:].
        smallest = i
        for j in range(i + 1, n):
            if result[j] < result[smallest]:
                smallest = j
        if smallest != i:
            result[i], result[smallest] = result[smallest], result[i]
    return result


if __name__ == '__main__':
    sample = [3, 1, 2]
    print("bubble_sort", sample, "->", bubble_sort(sample))
    print("insertion_sort", sample, "->", insertion_sort(sample))
    print("selection_sort", sample, "->", selection_sort(sample))
    print("исходный список не изменился:", sample)
