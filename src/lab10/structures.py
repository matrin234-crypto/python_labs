"""Стек и очередь как наборы функций (ЛР10).

Стек (LIFO) — обычный ``list``, вершина — последний элемент. ``append`` и
``pop`` с конца работают за O(1) амортизированно.

Очередь (FIFO) — ``collections.deque``: ``append`` и ``popleft`` работают за
O(1). На ``list`` удаление с начала (``pop(0)``) — O(n), потому что все
элементы сдвигаются (см. ``bench.py``).

Функции меняют переданный контейнер, поэтому ничего не возвращают. Исключение
из классов — только ``Node`` в ``linked_list.py``; здесь классов нет.

Пример::

    st = []
    stack_push(st, 1)
    stack_push(st, 2)
    stack_pop(st)        # 2
    stack_peek(st)       # 1

    from collections import deque
    q = deque()
    queue_enqueue(q, "a")
    queue_dequeue(q)     # 'a'
"""

from collections import deque

# Пары «закрывающая скобка -> открывающая».
BRACKETS = {")": "(", "]": "[", "}": "{"}
OPENING = "([{"


def stack_push(st: list, item) -> None:
    """Положить ``item`` на вершину стека.

    ``list.append`` добавляет в конец за O(1) амортизированно.

    >>> st = []
    >>> stack_push(st, 1); stack_push(st, 2)
    >>> st
    [1, 2]
    """
    st.append(item)


def stack_pop(st: list):
    """Снять верхний элемент стека и вернуть его.

    Raises:
        IndexError: если стек пуст (сообщение понятнее, чем голое
            ``pop from empty list``).

    >>> stack_pop([1, 2])
    2
    """
    if not st:
        raise IndexError("stack_pop: стек пуст — снимать нечего")
    return st.pop()


def stack_peek(st: list):
    """Вернуть верхний элемент без удаления.

    Для пустого стека возвращает ``None``.

    >>> stack_peek([1, 2])
    2
    >>> stack_peek([]) is None
    True
    """
    if not st:
        return None
    return st[-1]


def stack_is_empty(st: list) -> bool:
    """``True``, если стек пуст, иначе ``False``.

    >>> stack_is_empty([])
    True
    >>> stack_is_empty([1])
    False
    """
    return not st


def queue_enqueue(q: deque, item) -> None:
    """Добавить ``item`` в конец очереди (``deque.append`` — O(1)).

    >>> from collections import deque
    >>> q = deque()
    >>> queue_enqueue(q, "a")
    >>> q
    deque(['a'])
    """
    q.append(item)


def queue_dequeue(q: deque):
    """Взять элемент из начала очереди и вернуть его.

    ``deque.popleft()`` — O(1), в отличие от ``list.pop(0)``.

    Raises:
        IndexError: если очередь пуста.

    >>> from collections import deque
    >>> queue_dequeue(deque(["a", "b"]))
    'a'
    """
    if not q:
        raise IndexError("queue_dequeue: очередь пуста — брать нечего")
    return q.popleft()


def queue_peek(q: deque):
    """Вернуть первый элемент очереди без удаления (``None``, если пусто).

    >>> from collections import deque
    >>> queue_peek(deque(["a", "b"]))
    'a'
    >>> queue_peek(deque()) is None
    True
    """
    if not q:
        return None
    return q[0]


def queue_is_empty(q: deque) -> bool:
    """``True``, если очередь пуста, иначе ``False``.

    >>> from collections import deque
    >>> queue_is_empty(deque())
    True
    """
    return not q


def is_balanced(s: str) -> bool:
    """Проверить правильность скобочной последовательности через стек.

    Учитываются три вида скобок: ``()``, ``[]``, ``{}``. Любые другие
    символы игнорируются. Открывающая скобка кладётся в стек, закрывающая
    должна совпасть с вершиной; в конце стек обязан быть пуст.

    Raises:
        TypeError: если ``s`` — не строка.

    >>> is_balanced("(a[b]{c})")
    True
    >>> is_balanced("(]")
    False
    >>> is_balanced("([)]")
    False
    >>> is_balanced("")
    True
    """
    if not isinstance(s, str):
        raise TypeError(
            f"is_balanced: ожидалась строка, "
            f"получено {type(s).__name__}: {s!r}"
        )
    st = []
    for char in s:
        if char in OPENING:
            stack_push(st, char)
        elif char in BRACKETS:
            if stack_is_empty(st) or stack_pop(st) != BRACKETS[char]:
                return False
    return stack_is_empty(st)


if __name__ == '__main__':
    # Демонстрация работы функций на примерах из docstring.
    from collections import deque

    st = []
    stack_push(st, 1)
    stack_push(st, 2)
    stack_push(st, 3)
    print("стек после push 1, 2, 3:", st)
    print("stack_peek:", stack_peek(st))
    print("stack_pop:", stack_pop(st), "->", st)
    print("stack_is_empty:", stack_is_empty(st))

    q = deque()
    queue_enqueue(q, "a")
    queue_enqueue(q, "b")
    print("очередь после enqueue a, b:", q)
    print("queue_peek:", queue_peek(q))
    print("queue_dequeue:", queue_dequeue(q), "->", q)
    print("queue_is_empty:", queue_is_empty(q))

    for sample in ("(a[b]{c})", "(]", "([)]", "{[()]}"):
        print(f"is_balanced({sample!r}) = {is_balanced(sample)}")
