"""Односвязный список: узел ``Node`` и функции ``ll_*`` (ЛР10).

Список задаётся ссылкой на голову — ``Node`` или ``None`` для пустого
списка. ``Node`` — единственный класс в этой работе, и у него только
``__init__``: это запись из двух полей, всё поведение — в функциях.

Голова может смениться (``ll_prepend``, ``ll_insert(..., 0, ...)``,
``ll_remove`` и ``ll_reverse``), поэтому такие функции возвращают новую
голову и вызываются так::

    head = ll_prepend(head, 10)

Пример::

    head = ll_from_list([1, 2, 3])
    ll_repr(head)                 # '[1] -> [2] -> [3] -> None'
    head = ll_prepend(head, 0)
    ll_to_list(head)              # [0, 1, 2, 3]
    head = ll_reverse(head)
    ll_to_list(head)              # [3, 2, 1, 0]
"""


class Node:
    """Узел односвязного списка: значение и ссылка на следующий узел."""

    def __init__(self, value, next=None):
        self.value = value
        self.next = next


def ll_from_list(values: list) -> "Node | None":
    """Собрать список из обычного ``list`` за O(n).

    Идём по значениям с конца и добавляем каждое в голову — порядок
    сохраняется. ``ll_from_list([])`` возвращает ``None``.

    >>> ll_to_list(ll_from_list([1, 2, 3]))
    [1, 2, 3]
    >>> ll_from_list([]) is None
    True
    """
    head = None
    for value in reversed(values):
        head = ll_prepend(head, value)
    return head


def ll_to_list(head: "Node | None") -> list:
    """Значения списка от головы к хвосту (O(n)).

    >>> ll_to_list(ll_from_list([1, 2, 3]))
    [1, 2, 3]
    >>> ll_to_list(None)
    []
    """
    values = []
    current = head
    while current is not None:
        values.append(current.value)
        current = current.next
    return values


def ll_length(head: "Node | None") -> int:
    """Количество узлов: проход от головы до ``None`` (O(n)).

    >>> ll_length(ll_from_list([1, 2, 3]))
    3
    >>> ll_length(None)
    0
    """
    length = 0
    current = head
    while current is not None:
        length += 1
        current = current.next
    return length


def ll_prepend(head: "Node | None", value) -> Node:
    """Добавить ``value`` в начало за O(1) и вернуть новую голову.

    >>> head = ll_prepend(None, 2)
    >>> head = ll_prepend(head, 1)
    >>> ll_to_list(head)
    [1, 2]
    """
    return Node(value, next=head)


def ll_append(head: "Node | None", value) -> Node:
    """Добавить ``value`` в конец (O(n): проход до хвоста) и вернуть голову.

    Для пустого списка возвращает новый узел.

    >>> ll_to_list(ll_append(ll_from_list([1, 2]), 3))
    [1, 2, 3]
    >>> ll_to_list(ll_append(None, 1))
    [1]
    """
    new_node = Node(value)
    if head is None:
        return new_node
    current = head
    while current.next is not None:
        current = current.next
    current.next = new_node
    return head


def ll_insert(head: "Node | None", idx: int, value) -> Node:
    """Вставить ``value`` по индексу ``idx`` и вернуть голову.

    Допустимы ``idx == 0`` (вставка в начало) и ``idx == ll_length(head)``
    (вставка в конец). Вставка в начало — O(1), в остальные позиции — O(n):
    до места вставки нужно дойти от головы.

    Raises:
        IndexError: если ``idx`` вне диапазона ``[0, len]``.
        TypeError: если ``idx`` — не целое число.

    >>> ll_to_list(ll_insert(ll_from_list([2, 3]), 0, 1))
    [1, 2, 3]
    >>> ll_to_list(ll_insert(ll_from_list([1, 3]), 1, 2))
    [1, 2, 3]
    >>> ll_to_list(ll_insert(ll_from_list([1, 2]), 2, 3))
    [1, 2, 3]
    """
    if isinstance(idx, bool) or not isinstance(idx, int):
        raise TypeError(
            f"ll_insert: idx должен быть int, "
            f"получено {type(idx).__name__}: {idx!r}"
        )
    if idx < 0:
        raise IndexError(f"ll_insert: индекс {idx} вне диапазона [0, len]")

    if idx == 0:
        return ll_prepend(head, value)

    # Встаём НА узел с номером idx - 1, чтобы вставить после него.
    previous = head
    for _ in range(idx - 1):
        if previous is None:
            raise IndexError(
                f"ll_insert: индекс {idx} вне диапазона "
                f"[0, {ll_length(head)}]"
            )
        previous = previous.next
    if previous is None:
        raise IndexError(
            f"ll_insert: индекс {idx} вне диапазона "
            f"[0, {ll_length(head)}]"
        )

    previous.next = Node(value, next=previous.next)
    return head


def ll_remove(head: "Node | None", value) -> "Node | None":
    """Удалить **первое** вхождение ``value`` и вернуть новую голову.

    Поведение как у ``list.remove``: если значения нет — ``ValueError``.
    Удаление из начала — O(1), из середины/конца — O(n) из-за поиска.

    Raises:
        ValueError: если значения в списке нет.

    >>> ll_to_list(ll_remove(ll_from_list([1, 2, 3]), 2))
    [1, 3]
    >>> ll_to_list(ll_remove(ll_from_list([1, 2]), 1))
    [2]
    >>> ll_remove(ll_from_list([1]), 1) is None
    True
    """
    previous = None
    current = head
    while current is not None and current.value != value:
        previous = current
        current = current.next

    if current is None:
        raise ValueError(f"ll_remove: значения {value!r} в списке нет")

    if previous is None:
        # Удаляем голову — возвращаем следующий узел.
        return current.next
    previous.next = current.next
    return head


def ll_reverse(head: "Node | None") -> "Node | None":
    """Развернуть список на месте, итеративно, тремя ссылками.

    ``prev`` — уже развёрнутая часть, ``cur`` — текущий узел, ``nxt`` —
    следующий. На каждом шаге перенаправляем ``cur.next`` на ``prev``.
    Никакого копирования значений в ``list`` и сборки заново.

    >>> head = ll_from_list([1, 2, 3])
    >>> ll_repr(head)
    '[1] -> [2] -> [3] -> None'
    >>> ll_repr(ll_reverse(head))
    '[3] -> [2] -> [1] -> None'
    """
    prev = None
    cur = head
    while cur is not None:
        nxt = cur.next   # запомнили следующий узел
        cur.next = prev  # развернули ссылку
        prev = cur       # сдвинули prev
        cur = nxt        # сдвинули cur
    return prev


def ll_repr(head: "Node | None") -> str:
    """Строковое представление: ``[1] -> [2] -> [3] -> None``.

    Для пустого списка — ``None``.

    >>> ll_repr(ll_from_list([1, 2, 3]))
    '[1] -> [2] -> [3] -> None'
    >>> ll_repr(None)
    'None'
    """
    parts = []
    current = head
    while current is not None:
        parts.append(f"[{current.value}]")
        current = current.next
    parts.append("None")
    return " -> ".join(parts)


if __name__ == '__main__':
    # Демонстрация работы функций на примерах из docstring.
    head = ll_from_list([1, 2, 3])
    print("ll_from_list([1, 2, 3]):", ll_repr(head))
    print("ll_length:", ll_length(head))

    head = ll_prepend(head, 0)
    print("после ll_prepend(head, 0):", ll_repr(head))

    head = ll_append(head, 4)
    print("после ll_append(head, 4):", ll_repr(head))

    head = ll_insert(head, 2, 99)
    print("после ll_insert(head, 2, 99):", ll_repr(head))

    head = ll_remove(head, 99)
    print("после ll_remove(head, 99):", ll_repr(head))

    print("ll_repr до ll_reverse:  ", ll_repr(head))
    head = ll_reverse(head)
    print("ll_repr после ll_reverse:", ll_repr(head))
    print("ll_to_list:", ll_to_list(head))
