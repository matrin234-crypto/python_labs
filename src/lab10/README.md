# ЛР_10 — Структуры данных: стек, очередь, связный список и бенчмарки

Реализация базовых структур данных **без классов** (единственное исключение —
узел `Node`, у которого только `__init__`), сравнение их производительности
через `timeit` и разбор асимптотики.

## Состав работы

| Файл | Что внутри |
|---|---|
| [src/lab10/structures.py](/src/lab10/structures.py) | `stack_push`, `stack_pop`, `stack_peek`, `stack_is_empty`; `queue_enqueue`, `queue_dequeue`, `queue_peek`, `queue_is_empty`; `is_balanced` |
| [src/lab10/linked_list.py](/src/lab10/linked_list.py) | `Node` (только `__init__`) и `ll_from_list`, `ll_to_list`, `ll_length`, `ll_prepend`, `ll_append`, `ll_insert`, `ll_remove`, `ll_reverse`, `ll_repr` |
| [src/lab10/bench.py](/src/lab10/bench.py) | замеры `timeit`: очередь на `list` против `deque`, вставка в начало `list` против `ll_prepend` |
| [src/lab10/__init__.py](/src/lab10/__init__.py) | инициализация пакета `lab10` |
| [data/lab10/bench.csv](/data/lab10/bench.csv) | результат замеров: `operation,n,list,deque_or_ll,ratio` |
| [images/lab10/](/images/lab10) | скриншоты работы |

## Запуск

Все команды выполняются из корня проекта `python_labs`. Для кириллицы в
консоли:

```
$env:PYTHONUTF8 = "1"
```

Демонстрация структур и списка (примеры из docstring):

```
python -m src.lab10.structures
python -m src.lab10.linked_list
```

Бенчмарк: таблица в консоль и `data/lab10/bench.csv`:

```
python -m src.lab10.bench
```

Проверка доктестов (примеры из docstring выполняются как тесты):

```
python -m doctest src/lab10/structures.py src/lab10/linked_list.py
```

Реализовано по принципу no news is good news, так что если нужно подробнее, то:

```
python -m doctest -v src/lab10/structures.py src/lab10/linked_list.py
```

## Задание A. Стек и очередь — [structures.py](/src/lab10/structures.py)

Стек — это просто `list`, очередь — `collections.deque`; функции меняют
переданный контейнер и ничего не возвращают (кроме значений `pop`/`peek`).
Классов здесь нет.

| Функция | Поведение |
|---|---|
| `stack_push(st, item)` | `st.append(item)` — вершина в конце |
| `stack_pop(st)` | снимает и возвращает `st[-1]`; на пустом стеке — `IndexError` с понятным сообщением |
| `stack_peek(st)` | возвращает `st[-1]` без удаления; на пустом стеке — `None` |
| `stack_is_empty(st)` | `not st` |
| `queue_enqueue(q, item)` | `q.append(item)` — в конец |
| `queue_dequeue(q)` | `q.popleft()` — из начала; на пустой очереди — `IndexError` |
| `queue_peek(q)` | `q[0]` без удаления; на пустой очереди — `None` |
| `queue_is_empty(q)` | `not q` |
| `is_balanced(s)` | проверка скобок `()`, `[]`, `{}` через стек; `TypeError`, если `s` — не строка |

Выбор `stack_peek`/`queue_peek` («пусто → `None`») и `stack_pop`/`queue_dequeue`
(«пусто → `IndexError`») зафиксирован здесь и в docstring: `peek` — это
«посмотреть», отсутствие элемента для него нормально, а `pop`/`dequeue` —
«забрать», и молча вернуть `None` вместо значения было бы ошибкой.

Алгоритм: открывающая скобка кладётся в стек; для закрывающей проверяется, что
стек не пуст и его вершина — парная открывающая. В конце стек обязан быть пуст,
иначе остались незакрытые скобки. Время — O(n), дополнительная память — O(n) в
худшем случае (все скобки открывающие).

### Пример: все функции подряд

![structures](/images/lab10/image%20copy%202.png)

## Задание B. Связный список — [linked_list.py](/src/lab10/linked_list.py)

`Node` — единственный класс, и у него только конструктор:

```python
class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next
```

| Функция | Что делает | Сложность |
|---|---|---|
| `ll_from_list(values)` | собирает список из `list`; `[]` → `None` | O(n) |
| `ll_to_list(head)` | значения от головы к хвосту | O(n) |
| `ll_length(head)` | количество узлов | O(n) |
| `ll_prepend(head, value)` | новая голова, вставка в начало | **O(1)** |
| `ll_append(head, value)` | вставка в конец, возвращает голову | O(n) |
| `ll_insert(head, idx, value)` | вставка по индексу `0…len`; вне диапазона — `IndexError` | O(1) при `idx == 0`, иначе O(n) |
| `ll_remove(head, value)` | удаляет **первое** вхождение; нет значения — `ValueError` (как `list.remove`) | O(n) |
| `ll_reverse(head)` | разворот на месте тремя ссылками `prev`/`cur`/`nxt` | O(n), память O(1) |
| `ll_repr(head)` | `[1] -> [2] -> [3] -> None`; пустой — `None` | O(n) |

`ll_remove` реализован по значению, а не по индексу: это поведение `list.remove`
(первое вхождение, `ValueError`, если значения нет). Удаление головы
обрабатывается отдельно — возвращается `head.next`, иначе переставляется ссылка
предыдущего узла.

### Пример: все функции подряд

![ll](/images/lab10/image%20copy.png)

## Задание C. Бенчмарки — [bench.py](/src/lab10/bench.py)

`timeit` измеряет суммарное время `n` операций на `n = 10_000` и `n = 100_000`:

- очередь: `n` раз `list.pop(0)` против `n` раз `deque.popleft()`;
- вставка в начало: `n` раз `list.insert(0, x)` против `n` раз
  `head = ll_prepend(head, x)`.

Контейнер создаётся один раз в строке-`setup` (как в примере из задания), а
`number=n` выполняет ровно `n` операций над ним. Поэтому очередь «вычерпывается»
целиком, а в список вставки и связный список растут по ходу замера.

Результат (один прогон, абсолютные секунды зависят уже от железа, поэтому приведены соотношения):

![bench](/images/lab10/image.png)

В [data/lab10/bench.csv](/data/lab10/bench.csv) пишется через
`write_csv` из ЛР4.

## Выводы

- Стек на `list` — оптимальный выбор: `push`/`pop`/`peek` работают за O(1), а
  вершина — просто последний элемент.
- Очередь на `list` — плохая идея: `pop(0)` — O(n), и серия операций
  превращается в O(n²). `collections.deque` даёт O(1) с обоих концов, что
  подтвердили замеры (разрыв растёт с 23× до 179×).
- Односвязный список выигрывает там, где нужны вставка и удаление в начале:
  `ll_prepend` — O(1). Плата — доступ по индексу за O(n), дополнительная память
  на узлы и более сложный код со ссылками.
- Асимптотика важнее констант: на малых `n` разница может быть незаметна, но
  при росте данных O(n²) быстро проигрывает O(n).