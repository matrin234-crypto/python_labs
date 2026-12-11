# ЛР_09 — «База данных» на CSV: CRUD-функции над `students.csv` и CLI

Простейшее хранилище студентов на CSV-файле: набор функций с общим первым
аргументом `path` и консольная утилита на `argparse` с подкомандами
`add`, `list`, `find`, `remove`, `update` и ★`stats`.

## Состав работы

| Файл | Что внутри |
|---|---|
| [src/lab09/group.py](/src/lab09/group.py) | `ensure_storage`, `load_students`, `save_students`, `add_student`, `list_students`, `find_students`, `remove_student`, `update_student`, ★`stats` |
| [src/lab09/cli_students.py](/src/lab09/cli_students.py) | подкоманды `add`, `list`, `find`, `remove`, `update`, ★`stats`, общий `--db` |
| [src/lab09/__init__.py](/src/lab09/__init__.py) | инициализация пакета `lab09` |
| [data/lab09/students.csv](/data/lab09/students.csv) | итоговое состояние хранилища после сценария из README |
| [images/lab09/](/images/lab09) | скриншоты работы и их текстовые расшифровки |

## Запуск

Все команды выполняются из корня проекта `python_labs`. Кириллица в консоли
PowerShell:

```powershell
$env:PYTHONUTF8 = "1"
python -m src.lab09.cli_students list --sort gpa
```

Справка по утилите и по любой подкоманде:

```powershell
python -m src.lab09.cli_students --help
python -m src.lab09.cli_students add --help
python -m src.lab09.cli_students list --help
```

## Формат CSV

Файл `data/lab09/students.csv`, заголовок — те же поля, что и у записи
`Student` из ЛР8 (`STUDENT_FIELDS`):

```csv
fio,birthdate,group,gpa
Иванов Иван Иванович,2007-05-14,БИВТ-26-6-1,4.30
...
```

| Колонка | Тип в CSV | Правило (проверяет `student_from_dict` из ЛР8) |
|---|---|---|
| `fio` | строка | непустая строка |
| `birthdate` | `YYYY-MM-DD` | существующая дата не в будущем |
| `group` | строка | непустая строка, например `БИВТ-26-6-1` |
| `gpa` | число строкой | `0 <= gpa <= 5`, запятая как разделитель допустима |

В памяти `gpa` — всегда `float`: приведение делает `student_from_dict`
(`_coerce_gpa`), поэтому в CSV может лежать и `4.3`, и `4,30`.


## Задание A. Функции хранилища и CRUD — [group.py](/src/lab09/group.py)

Классов в коде нет: состояние — это сам файл, а функции получают его путь
первым аргументом.

| Функция | Что делает |
|---|---|
| `ensure_storage(path)` | создаёт каталог и файл с заголовком `fio,birthdate,group,gpa`, если файла нет (или он пуст) |
| `load_students(path) -> list[dict]` | читает все записи через `csv.DictReader` + `student_from_dict` |
| `save_students(path, students)` | перезаписывает файл целиком через `csv.DictWriter` |
| `add_student(path, student)` | добавление записи; дубликат по ФИО — `ValueError` |
| `list_students(path, sort_by=None)` | все записи, `sort_by="fio"` или `"gpa"` |
| `find_students(path, substr)` | поиск подстроки в ФИО без учёта регистра |
| `remove_student(path, fio) -> int` | удаляет **все** записи с таким ФИО, возвращает их количество |
| `update_student(path, fio, **fields) -> bool` | меняет поля первой записи с таким ФИО |
| ★ `stats(path) -> dict` | количество, min/max/avg GPA, распределение по группам, топ-5 |

### «Загрузить → изменить → сохранить»

CSV не умеет менять одну строку на месте, поэтому каждая изменяющая операция
устроена одинаково:

```python
def add_student(path, student):
    record = student_to_dict(student)      # validate_student + копия, gpa -> float
    students = load_students(path)         # весь файл в список словарей
    if any(_fio_key(row["fio"]) == _fio_key(record["fio"]) for row in students):
        raise ValueError(...)              # запрет дубликатов
    students.append(record)                # изменение в памяти
    save_students(path, students)          # перезапись файла целиком
```

Читающие операции (`list_students`, `find_students`, `stats`) файл не трогают.

### Валидация

- **На чтении.** `load_students` проверяет наличие строки-заголовка и прогоняет
  каждую строку через `student_from_dict`; в ошибке есть номер записи:
  `students.csv: запись #3: gpa: ожидалось 0 <= gpa <= 5, получено '9'`.
- **На записи.** `save_students` копирует и валидирует все записи через
  `student_to_dict` **до** открытия файла, поэтому при ошибке файл не остаётся
  наполовину записанным.
- `add_student` принимает уже готовую запись `Student` (как в ЛР8);
  `update_student` валидирует результат слияния полей.

`update_student` различает три ошибки:

```python
update_student(path, "Иванов Иван Иванович", email="x")  # KeyError: неизвестное поле
update_student(path, "Иванов Иван Иванович", gpa=7)      # ValueError: gpa вне 0..5
update_student(path, "Нет Такого", gpa=4.5)              # False: запись не найдена
```

ФИО сравнивается без учёта регистра и пробелов по краям (`_fio_key` →
`strip().casefold()`), поэтому `remove --fio 'иванов иван иванович'` находит
`Иванов Иван Иванович`. Сортировка в `list_students` — по возрастанию
(`sorted` без `reverse`), так что `--sort gpa` показывает худший балл первым.

### ★ Аналитика `stats(path)`

```python
{
    "count": 6,
    "min_gpa": 4.15,
    "max_gpa": 5.0,
    "avg_gpa": 4.533333333333333,
    "groups": {"БИВТ-25-6-1": 1, "БИВТ-26-6-1": 2,
               "БИВТ-26-6-2": 2, "БИВТ-27-6-1": 1},
    "top_5_students": [{"fio": "Кузнецова Анна Дмитриевна", "gpa": 5.0}, ...],
}
```

Топ-5 сортируется по убыванию `gpa`, при равных баллах — по ФИО, чтобы
результат был воспроизводимым. Пустое хранилище даёт `count = 0` и `None`
в GPA-полях.

## Задание B. CLI — [cli_students.py](/src/lab09/cli_students.py)

| Подкоманда | Аргументы | Что делает |
|---|---|---|
| `add` | `--fio --birthdate --group --gpa` | добавляет студента (печатает запись через `format_student`) |
| `list` | `[--sort fio\|gpa]` | выводит всех, по одной записи на строку, и `Всего: N` |
| `find` | `--q <подстрока>` | поиск по ФИО без учёта регистра |
| `remove` | `--fio` | удаляет все записи с ФИО и печатает `Удалено записей: N` |
| `update` | `--fio [--gpa] [--group] [--birthdate]` | меняет поля записи |
| ★ `stats` | — | печатает аналитику по группе |

Общий параметр `--db` (по умолчанию `data/lab09/students.csv`) можно указывать
и до подкоманды, и после неё:

```powershell
python -m src.lab09.cli_students --db data/lab09/students.csv list
python -m src.lab09.cli_students list --db data/lab09/students.csv
```

Чтобы второй вариант не перетирал путь, заданный до подкоманды, у подкоманд
`--db` объявлен с `default=argparse.SUPPRESS`:

```python
def add_db_argument(parser, *, suppress):
    parser.add_argument(
        "--db",
        default=argparse.SUPPRESS if suppress else DEFAULT_DB,
        metavar="PATH",
        help=f"путь к CSV-хранилищу (по умолчанию {DEFAULT_DB})",
    )
```

`add` собирает запись через `student_from_dict`, поэтому `--gpa '4,15'`
и `--gpa 4.15` дают одно и то же (`gpa = 4.15`), а `--gpa 7` отсекается
валидацией ЛР8.

### Обработка ошибок

| Ситуация | Сообщение | Код возврата |
|---|---|---|
| `gpa` вне 0…5 | `Ошибка: gpa: ожидалось 0 <= gpa <= 5, получено 7.0` | `1` |
| дубликат по ФИО | `Ошибка: студент с ФИО 'Иванов Иван Иванович' уже есть в data\lab09\students.csv` | `1` |
| несуществующая дата | `Ошибка: birthdate: '2007-02-30' — несуществующая дата (...)` | `1` |
| `update` несуществующего ФИО | `Ошибка: студент с ФИО 'Нет Такого' не найден` | `1` |
| неизвестный `--sort` / нет обязательного аргумента | `usage: ...` + `error: ...` от argparse | `2` |
| не указана подкоманда | печатается `--help` + сообщение в stderr | `1` |

Ошибки данных печатаются в stderr в `main()`; исключения `ValueError`,
`KeyError` и `FileNotFoundError` перехватываются в одном месте.

## Результаты

Сценарий из шести команд подряд (база — исходные 6 записей):

```powershell
python -m src.lab09.cli_students list --sort gpa
```

```text
Морозова О.И. (БИВТ-26-6-2), 19 лет, GPA 3.60
Смирнов А.В. (БИВТ-26-6-1), 19 лет, GPA 3.90
Иванов И.И. (БИВТ-26-6-1), 19 лет, GPA 4.30
Соколов П.А. (БИВТ-25-6-1), 20 лет, GPA 4.40
Петрова М.С. (БИВТ-26-6-2), 19 лет, GPA 4.75
Кузнецова А.Д. (БИВТ-27-6-1), 18 лет, GPA 5.00
Всего: 6
```

```powershell
python -m src.lab09.cli_students add --fio 'Красавин Андрей Викторович' --birthdate 2008-04-10 --group 'БИВТ-26-6-2' --gpa '4.1'
```
```text
Добавлен студент: Красавин А.В. (БИВТ-26-6-2), 18 лет, GPA 4.10
```
![add](/images/lab09/add.png)
```powershell
python -m src.lab09.cli_students find --q 'иван'
```
```text
Иванов И.И. (БИВТ-26-6-1), 19 лет, GPA 4.30
Найдено: 1
```
![find](/images/lab09/find.png)
```powershell
python -m src.lab09.cli_students update --fio 'Смирнов Алексей Викторович' --gpa 4.60
```
```text
Обновлена запись: Смирнов А.В. (БИВТ-26-6-1), 19 лет, GPA 4.60
```
![upd](/images/lab09/upd.png)
```powershell
python -m src.lab09.cli_students remove --fio 'Красавин Андрей Викторович''
```
```text
Удалено записей: 1
```
![rem](/images/lab09/rem.png)
```powershell
python -m src.lab09.cli_students stats
```
```text
Студентов: 6
GPA: min 4.15, max 5.00, avg 4.53
По группам:
  БИВТ-25-6-1: 1
  БИВТ-26-6-1: 2
  БИВТ-26-6-2: 2
  БИВТ-27-6-1: 1
Топ-5 по GPA:
  1. Кузнецова Анна Дмитриевна — 5.00
  2. Петрова Мария Сергеевна — 4.75
  3. Смирнов Алексей Викторович — 4.60
  4. Соколов Павел Андреевич — 4.40
  5. Иванов Иван Иванович — 4.30
```
![stats](/images/lab09/stats.png)

Финальная проверка `list`:

```text
Иванов И.И. (БИВТ-26-6-1), 19 лет, GPA 4.30
Петрова М.С. (БИВТ-26-6-2), 19 лет, GPA 4.75
Смирнов А.В. (БИВТ-26-6-1), 19 лет, GPA 4.60
Кузнецова А.Д. (БИВТ-27-6-1), 18 лет, GPA 5.00
Соколов П.А. (БИВТ-25-6-1), 20 лет, GPA 4.40
Никитин А.П. (БИВТ-26-6-2), 19 лет, GPA 4.15
Всего: 6
```

### Итоговый `students.csv`

```csv
fio,birthdate,group,gpa
Иванов Иван Иванович,2007-05-14,БИВТ-26-6-1,4.3
Петрова Мария Сергеевна,2007-08-21,БИВТ-26-6-2,4.75
Смирнов Алексей Викторович,2007-09-20,БИВТ-26-6-1,4.6
Кузнецова Анна Дмитриевна,2008-01-11,БИВТ-27-6-1,5.0
Соколов Павел Андреевич,2006-03-12,БИВТ-25-6-1,4.4
Никитин Артём Павлович,2007-12-03,БИВТ-26-6-2,4.15
```

Файл записан `csv.DictWriter` с `lineterminator="\n"` и `encoding="utf-8"`,
поэтому `4.30` в тексте выглядит как `4.3`: это одно и то же число `float`.