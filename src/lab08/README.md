# ЛР_08 - Модель данных без классов: запись Student как словарь, валидация и сериализация.

## Структура

```text
python_labs/
├─ src/
│   └─ lab08/
│       ├─ __init__.py
│       ├─ models.py        # запись Student: конструктор, валидация, функции
│       ├─ serialize.py     # JSON/CSV, политики strict и skip
│       ├─ demo.py          # демонстрация + 21 проверка
│       └─ README.md        # этот отчёт
├─ data/
│   └─ lab08/
│       ├─ students_input.json
│       ├─ students_output.json
│       ├─ students_bad.json
│       └─ students.csv
└─ images/
    └─ lab08/
        ├─ roundtrip.png
        ├─ validation.png
        ├─ bad_records.png
        └─ demo_output.txt
```

## Состав работы

| Файл | Что внутри |
|---|---|
| [src/lab08/models.py](/src/lab08/models.py) | `STUDENT_FIELDS`, `make_student`, `validate_student`, `student_age`, `format_student`, `student_to_dict`, `student_from_dict`, ★`update_student` |
| [src/lab08/serialize.py](/src/lab08/serialize.py) | `students_to_json`, `students_from_json`, ★`students_from_csv`, политики `strict`/`skip` |
| [src/lab08/demo.py](/src/lab08/demo.py) | воспроизводимая демонстрация всех требований и 21 проверка |
| [data/lab08/students_input.json](/data/lab08/students_input.json) | 4 корректные записи на вход |
| [data/lab08/students_output.json](/data/lab08/students_output.json) | результат `students_to_json` (JSON «после») |
| [data/lab08/students_bad.json](/data/lab08/students_bad.json) | 7 записей, из них 5 битых: дата, `gpa = 7`, нет поля, формат даты, пустое ФИО |
| [data/lab08/students.csv](/data/lab08/students.csv) | ★ пример CSV с заголовком `fio,birthdate,group,gpa` |
| [images/lab08/demo_output.txt](/images/lab08/demo_output.txt) | полный лог прогона демонстрации |

## Запуск

Все команды выполняются из корня проекта `python_labs`. Для кириллицы в консоли
используйте `chcp 65001` (или `PYTHONUTF8=1`).

```bash
chcp 65001
python -m src.lab08.demo
```

Скрипт печатает примеры работы функций, ожидаемые `ValueError` для неверной даты
и `gpa = 7`, round-trip JSON, обе политики на `students_bad.json`, чтение CSV
и в конце — `OK: 21 проверок`.

Отдельные функции можно вызвать из интерактивной сессии:

```python
from datetime import date
from src.lab08.models import make_student, format_student
from src.lab08.serialize import students_from_json

s = make_student("Иванов Иван Иванович", "2007-05-14", "БИВТ-26-6-1", 4.3)
print(format_student(s, today=date(2026, 5, 14)))
# Иванов И.И. (БИВТ-26-6-1), 19 лет, GPA 4.30

students = students_from_json("data/lab08/students_input.json")
print(len(students))   # 4
```

## Структура записи `Student`

Запись — это обычный `dict`; классов в коде нет, только словари и функции.
Ключи фиксированы константой:

```python
STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")
```

| Поле | Тип в записи | Правило |
|---|---|---|
| `fio` | `str` | непустая строка после `strip()` |
| `birthdate` | `str` | ровно `YYYY-MM-DD`, дата существует и не в будущем |
| `group` | `str` | непустая строка после `strip()`, например `БИВТ-26-6-1` |
| `gpa` | `float` | число (`int` или `float`, **не** `bool`), `0 <= gpa <= 5`; `int` приводится к `float` |

Пример корректной записи:

```json
{
  "fio": "Иванов Иван Иванович",
  "birthdate": "2007-05-14",
  "group": "БИВТ-26-6-1",
  "gpa": 4.3
}
```

## Задание A. Модель `Student` — [models.py](/src/lab08/models.py)

### `make_student(fio, birthdate, group, gpa) -> dict`

Функция-конструктор: проверяет каждое поле, нормализует строки (`strip()`)
и `gpa` (`float`) и только потом собирает словарь. Никаких `print("warning")`:
плохие данные — это `ValueError` с именем поля и причиной.

```python
def make_student(fio, birthdate, group, gpa):
    rec = {
        "fio": _check_text_field("fio", fio),
        "birthdate": _check_birthdate(birthdate),
        "group": _check_text_field("group", group),
        "gpa": _check_gpa(gpa),
    }
    validate_student(rec)
    return rec
```

```text
>>> make_student("Иванов Иван Иванович", "2007-05-14", "БИВТ-26-6-1", 4)
{'fio': 'Иванов Иван Иванович', 'birthdate': '2007-05-14', 'group': 'БИВТ-26-6-1', 'gpa': 4.0}
>>> make_student("Ошибкина Дата Нетовна", "2003-02-30", "БИВТ-24-6-2", 4.0)
ValueError: birthdate: '2003-02-30' — несуществующая дата (day 30 must be in range 1..28 ...)
>>> make_student("Семибалов Отличник Петрович", "2006-04-01", "БИВТ-25-6-1", 7)
ValueError: gpa: ожидалось 0 <= gpa <= 5, получено 7
```

### `validate_student(rec) -> None`

Проверяет готовую запись и ничего не возвращает. Сначала — **ровно** набор
ключей (`set(rec) == set(STUDENT_FIELDS)`, ни лишних, ни пропущенных),
затем — значение каждого поля теми же проверками, что и в конструкторе.

```python
missing = [field for field in STUDENT_FIELDS if field not in rec]
extra = [key for key in rec if key not in STUDENT_FIELDS]
if missing or extra:
    raise ValueError("student: неверный набор ключей; ...")

_check_text_field("fio", rec["fio"])
_check_birthdate(rec["birthdate"])
_check_text_field("group", rec["group"])
_check_gpa(rec["gpa"])
```

Дата проверяется строго: сначала регулярка `^\d{4}-\d{2}-\d{2}$`, затем
`date.fromisoformat`. Одной регулярки мало (`2003-02-30` проходит по формату,
но такой даты нет), а одного `fromisoformat` — тоже (в Python 3.11+ он принимает
и `20030230`). Поэтому нужны обе проверки. Дата в будущем запрещена.

### `student_age(rec, today=None) -> int`

Полных лет на дату `today` (по умолчанию `date.today()`). День рождения
в текущем году учитывается:

```python
before_birthday = (today.month, today.day) < (born.month, born.day)
return today.year - born.year - int(before_birthday)
```

```text
>>> s = make_student("Смирнов Алексей Викторович", "2007-09-20", "БИВТ-26-6-1", 3.9)
>>> student_age(s, today=date(2026, 9, 19))
18
>>> student_age(s, today=date(2026, 9, 20))
19
```

### `format_student(rec) -> str`

Красивый вывод: `Иванов И.И. (БИВТ-26-6-1), 19 лет, GPA 4.30`. Фамилия берётся
целиком, из остальных слов ФИО — первые буквы с точкой (как в ЛР1
`05_initials_and_len.py`). Слово «год» согласуется с числом (`21 год`, `22 года`,
`25 лет`), `GPA` печатается с двумя знаками. Необязательный `today` нужен, чтобы
вывод был воспроизводимым.

```python
def _short_name(fio):
    parts = fio.split()
    return f"{parts[0]} {''.join(p[0].upper() + '.' for p in parts[1:])}".strip()
```

### `student_to_dict(rec) -> dict` и `student_from_dict(d) -> dict`

`student_to_dict` валидирует запись и возвращает **новую** копию (не тот же
объект): иначе `json` или правка копии могли бы изменить исходный словарь —
та же ловушка с двумя именами на один объект, что в ЛР3.

`student_from_dict` — десериализация: берёт из словаря ровно `STUDENT_FIELDS`,
игнорирует лишние ключи, приводит `gpa` к `float` и валидирует результат.
Пропущенное поле или неверное значение — `ValueError`.

### ★ `update_student(rec, **fields) -> dict`

Возвращает новую запись, исходная не меняется. Неизвестный ключ — `KeyError`,
неверное значение — `ValueError` (проверка идёт через `student_from_dict` →
`validate_student`, поэтому `gpa` нормализуется к `float`).

```text
>>> s1 = make_student("Иванов Иван Иванович", "2007-05-14", "БИВТ-26-6-1", 4.3)
>>> s2 = update_student(s1, gpa=4.8)
>>> s1["gpa"]
4.3
>>> update_student(s1, email="ivanov@example.com")
KeyError: "update_student: неизвестные поля ['email']; ..."
```

## Задание B. Сериализация — [serialize.py](/src/lab08/serialize.py)

### `students_to_json(students, path)`

Сохраняет список записей в JSON-массив с `ensure_ascii=False` и `indent=2`.
Все записи проверяются и копируются через `student_to_dict` **до** записи файла:
при ошибке в одной записи файл не останется наполовину записанным. Каталог
создаётся автоматически, в конце файла — перевод строки.

```python
data = [student_to_dict(student) for student in students]
text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"

target = Path(path)
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(text, encoding="utf-8")
```

### `students_from_json(path, *, policy="strict") -> list[dict]`

Читает JSON-массив, каждую запись прогоняет через `student_from_dict`.
Верхний уровень обязан быть массивом, иначе `ValueError`; отсутствующий файл —
`FileNotFoundError`.

### Политика обработки битых записей

**Выбрана политика `strict` по умолчанию**: первая же ошибка — `ValueError`,
в сообщении есть имя файла, номер записи (нумерация с 1) и причина.
Дополнительно реализована `skip`, её можно включить явно — удобно для чтения
частично испорченных выгрузок.

| Политика | Поведение |
|---|---|
| `strict` (по умолчанию) | первая битая запись → `ValueError` с номером и причиной; ничего не возвращается |
| `skip` | битые записи пропускаются; в конце печатается, сколько пропущено и почему; возвращаются только корректные записи |

```text
>>> students_from_json("data/lab08/students_bad.json")
ValueError: students_bad.json: запись #2: birthdate: '2003-02-30' —
несуществующая дата (day 30 must be in range 1..28 for month 2 in year 2003)

>>> good = students_from_json("data/lab08/students_bad.json", policy="skip")
students_bad.json: пропущено 5 из 7 записей:
  - запись #2: birthdate: '2003-02-30' — несуществующая дата (...)
  - запись #3: gpa: ожидалось 0 <= gpa <= 5, получено 7
  - запись #4: student: в записи нет полей ['group']
  - запись #5: birthdate: ожидался формат YYYY-MM-DD, получено '14.05.2007'
  - запись #6: fio: пустая строка
>>> len(good)
2
```

### JSON до/после преобразования

До — [students_input.json](/data/lab08/students_input.json):

```json
[
  {
    "fio": "Иванов Иван Иванович",
    "birthdate": "2007-05-14",
    "group": "БИВТ-26-6-1",
    "gpa": 4.3
  },
  {
    "fio": "Кузнецова Анна Дмитриевна",
    "birthdate": "2008-02-29",
    "group": "БИВТ-27-6-1",
    "gpa": 5.0
  }
]
```

После `students_to_json` — [students_output.json](/data/lab08/students_output.json):

```json
[
  {
    "fio": "Иванов Иван Иванович",
    "birthdate": "2007-05-14",
    "group": "БИВТ-26-6-1",
    "gpa": 4.3
  },
  {
    "fio": "Кузнецова Анна Дмитриевна",
    "birthdate": "2008-02-29",
    "group": "БИВТ-27-6-1",
    "gpa": 5.0
  }
]
```

Для этих данных запись «туда-обратно» совпадает: `students_from_json(output) ==
students`. Нормализация всё равно происходит: `gpa` всегда становится `float`
(если во входном JSON было `5`, в выходном будет `5.0`), строки обрезаются по
краям, лишние ключи при десериализации отбрасываются, а порядок ключей
фиксирован `STUDENT_FIELDS`.

### ★ `students_from_csv(path, *, policy="strict") -> list[dict]`

Читает CSV через `csv.DictReader` (заголовок `fio,birthdate,group,gpa`),
проверяет наличие нужных колонок и применяет ту же политику, что и JSON.
Кодировка — `utf-8-sig`, чтобы корректно читался BOM после Excel.

**Где лечится строковый `gpa` из CSV.** В `student_from_dict` — в одном месте
для всех источников. Вспомогательная `_coerce_gpa` принимает числовую строку,
заменяет десятичную запятую на точку, приводит к `float` и отдаёт значение в
`_check_gpa` (диапазон `0…5`, не `bool`). `students_from_csv` ничего не
конвертирует сам, поэтому JSON и CSV проходят через одну и ту же валидацию:

```python
def _coerce_gpa(value):
    if isinstance(value, str):
        value = float(value.strip().replace(",", "."))
    return _check_gpa(value)
```

```text
>>> students_from_csv("data/lab08/students.csv")
[{'fio': 'Соколов Павел Андреевич', 'birthdate': '2005-03-12',
  'group': 'БИВТ-24-6-1', 'gpa': 4.4}, ...]
>>> type(students_from_csv("data/lab08/students.csv")[0]["gpa"])
<class 'float'>
```


---

## Результаты

Полный прогон `python -m src.lab08.demo` — в
[images/lab08/demo_output.txt](/images/lab08/demo_output.txt). Ключевые фрагменты:

```text
[3] Корректные записи: JSON -> list[dict] -> JSON
  students_from_json(students_input.json): загружено 4 записи
    Иванов И.И. (БИВТ-26-6-1), 19 лет, GPA 4.30
    Петрова М.С. (БИВТ-25-6-2), 19 лет, GPA 4.75
    Смирнов А.В. (БИВТ-26-6-1), 18 лет, GPA 3.90
    Кузнецова А.Д. (БИВТ-27-6-1), 18 лет, GPA 5.00
  students_to_json(...): сохранено 4 записи в students_output.json
  students_from_json(students_output.json): загружено 4 записи

[4] Битые записи и политики обработки (students_bad.json)
  students_from_json(bad) — политика strict (по умолчанию)
    -> ValueError: students_bad.json: запись #2: birthdate: '2003-02-30' —
       несуществующая дата (day 30 must be in range 1..28 for month 2 in year 2003)
  ...
  policy='skip': загружено 2 записи

[5] ★ students_from_csv: gpa из CSV приводится к float
  students_from_csv(students.csv): загружено 3 записи
    Соколов П.А. (БИВТ-24-6-1), 21 год, GPA 4.40  (type(gpa) = float)
    ...

OK: 21 проверок
```

Отдельно видно срабатывание валидации на требованиях из задания:

```text
make_student(..., birthdate='2003-02-30')
  -> ValueError: birthdate: '2003-02-30' — несуществующая дата (...)
make_student(..., gpa=7)
  -> ValueError: gpa: ожидалось 0 <= gpa <= 5, получено 7
```

## Скриншоты работы

| Что показано | Файл |
|---|---|
| корректные записи «туда-обратно» | [images/lab08/roundtrip.png](/images/lab08/roundtrip.png) |
| запись с неверной датой и `gpa = 7` | [images/lab08/validation.png](/images/lab08/validation.png) |
| политики `strict`/`skip` на битом JSON | [images/lab08/bad_records.png](/images/lab08/bad_records.png) |
| полный текстовый лог прогона | [images/lab08/demo_output.txt](/images/lab08/demo_output.txt) |

## Выводы

- Модель без класса получилась: все функции полагаются на
  `STUDENT_FIELDS`, а конструктор и `validate_student` — единственные места,
  где проверяются данные. Поэтому ошибка ловится на входе, а не где-то в
  середине обработки.
- Одной проверки формата даты может быть недостаточно: `2003-02-30` проходит регулярку,
  но не существует. Связка «строгая регулярка + `date.fromisoformat`» отсекает
  и неверный формат, и несуществующие даты, и будущие даты.
- `gpa` удобно нормализовать к `float` на границе данных: `int` из JSON,
  строка из CSV и число с запятой из Excel превращаются в одно и то же значение
  в `student_from_dict` → `_coerce_gpa`. Валидация при этом остаётся одна.
- Возврат копий (`student_to_dict`, `update_student`) защищает от изменения
  исходной записи: в Python два имени могут указывать на один словарь.
- Политика `strict` по умолчанию выбрана сознательно: программа, которая молча
  работает с неверными данными, хуже программы, которая упала. `skip` остаётся
  доступным для разбора частично испорченных выгрузок, и он не молчит —
  печатает номера и причины пропуска.


