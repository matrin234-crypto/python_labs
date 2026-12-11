"""CRUD-хранилище студентов в CSV-файле (ЛР9).

Каждая функция получает путь к CSV-файлу первым аргументом и работает
по схеме «загрузить → изменить → сохранить»::

    add_student("data/lab09/students.csv", student)
    find_students("data/lab09/students.csv", "Иван")

Классов нет: общее состояние (файл) передаётся явно через ``path``.
Во втором семестре ровно этот аргумент превратится в ``self``.
"""

import csv
from pathlib import Path

from src.lab08.models import (
    STUDENT_FIELDS,
    student_from_dict,
    student_to_dict,
)

# Заголовок CSV — те же поля, что и у записи Student из ЛР8.
HEADER = STUDENT_FIELDS

# Поля, по которым разрешено сортировать в list_students().
SORT_KEYS = ("fio", "gpa")

# Сколько лучших студентов возвращает ★stats().
TOP_N = 5

# utf-8-sig при чтении: корректно читает файл и с BOM (например, из Excel).
READ_ENCODING = "utf-8-sig"
WRITE_ENCODING = "utf-8"
NEWLINE = "\n"


def _fio_key(fio) -> str:
    """Ключ сравнения ФИО: без пробелов по краям и без учёта регистра."""
    if not isinstance(fio, str):
        raise ValueError(
            f"fio: ожидалась строка, получено {type(fio).__name__}: {fio!r}"
        )
    return fio.strip().casefold()


def _check_sort_key(sort_by) -> None:
    """Проверяет, что сортировка возможна по указанному полю."""
    if sort_by not in SORT_KEYS:
        raise ValueError(
            f"sort_by: ожидалось одно из {SORT_KEYS} или None, "
            f"получено {sort_by!r}"
        )


def ensure_storage(path) -> None:
    """Создаёт файл с заголовком ``fio,birthdate,group,gpa``, если его нет.

    Заодно создаёт каталог хранилища и восстанавливает заголовок, если файл
    существует, но пуст.
    """
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and target.stat().st_size > 0:
        return
    target.write_text(",".join(HEADER) + NEWLINE, encoding=WRITE_ENCODING)


def load_students(path) -> list[dict]:
    """Читает все записи из CSV и валидирует каждую через ``student_from_dict``.

    ``gpa`` из CSV приходит строкой, поэтому приведение к ``float`` делает
    ``student_from_dict`` (через ``_coerce_gpa``). Битая строка, файл без
    заголовка или чужие колонки — ``ValueError`` с номером записи.
    """
    ensure_storage(path)
    target = Path(path)
    try:
        with target.open("r", encoding=READ_ENCODING, newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            fieldnames = reader.fieldnames or []
            missing = [field for field in HEADER if field not in fieldnames]
            if missing:
                raise ValueError(
                    f"{target}: в заголовке CSV нет колонок {missing}; "
                    f"ожидался заголовок {','.join(HEADER)}"
                )
            raw_records = list(reader)
    except UnicodeDecodeError as error:
        raise ValueError(
            f"{target}: файл не является текстом в кодировке UTF-8"
        ) from error

    students = []
    for number, raw in enumerate(raw_records, start=1):
        try:
            students.append(student_from_dict(raw))
        except ValueError as error:
            raise ValueError(
                f"{target.name}: запись #{number}: {error}"
            ) from error
    return students


def save_students(path, students) -> None:
    """Перезаписывает файл целиком через ``csv.DictWriter``.

    Все записи проверяются и копируются через ``student_to_dict`` до открытия
    файла, поэтому при ошибке файл не остаётся наполовину записанным.
    """
    if not isinstance(students, (list, tuple)):
        raise ValueError(
            f"students: ожидался список записей, "
            f"получено {type(students).__name__}"
        )
    rows = [student_to_dict(student) for student in students]

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding=WRITE_ENCODING, newline="") as csv_file:
        writer = csv.DictWriter(
            csv_file, fieldnames=HEADER, lineterminator=NEWLINE
        )
        writer.writeheader()
        writer.writerows(rows)


def list_students(path, sort_by=None) -> list[dict]:
    """Возвращает всех студентов; ``sort_by`` — ``"fio"`` или ``"gpa"``.

    Сортировка по возрастанию (``sorted`` без ``reverse``), чтобы результат
    был предсказуемым: ``--sort gpa`` — от худшего балла к лучшему.
    """
    students = load_students(path)
    if sort_by is None:
        return students
    _check_sort_key(sort_by)
    return sorted(students, key=lambda record: record[sort_by])


def add_student(path, student) -> None:
    """Добавляет студента: ``validate_student`` → load → append → save.

    Дубликат по ФИО (без учёта регистра) запрещён — ``ValueError``.
    """
    record = student_to_dict(student)
    students = load_students(path)
    key = _fio_key(record["fio"])
    if any(_fio_key(row["fio"]) == key for row in students):
        raise ValueError(
            f"студент с ФИО {record['fio']!r} уже есть в {Path(path)}"
        )
    students.append(record)
    save_students(path, students)


def find_students(path, substr: str) -> list[dict]:
    """Все записи, в ФИО которых входит ``substr`` (без учёта регистра)."""
    if not isinstance(substr, str):
        raise ValueError(
            f"substr: ожидалась строка, "
            f"получено {type(substr).__name__}: {substr!r}"
        )
    needle = substr.strip().casefold()
    return [
        row for row in load_students(path) if needle in row["fio"].casefold()
    ]


def remove_student(path, fio: str) -> int:
    """Удаляет **все** записи с таким ФИО и возвращает их количество."""
    key = _fio_key(fio)
    students = load_students(path)
    kept = [row for row in students if _fio_key(row["fio"]) != key]
    removed = len(students) - len(kept)
    if removed:
        save_students(path, kept)
    return removed


def update_student(path, fio: str, **fields) -> bool:
    """Обновляет поля **первой** записи с таким ФИО.

    Неизвестный ключ — ``KeyError``, неверное значение — ``ValueError``,
    итоговая запись валидируется. ``True``, если запись найдена, иначе
    ``False`` (файл при этом не перезаписывается).
    """
    unknown = [key for key in fields if key not in HEADER]
    if unknown:
        raise KeyError(
            f"update_student: неизвестные поля {unknown}; "
            f"допустимые поля: {HEADER}"
        )
    if not fields:
        raise ValueError(
            "update_student: не указано ни одного поля для обновления"
        )

    key = _fio_key(fio)
    students = load_students(path)
    for index, row in enumerate(students):
        if _fio_key(row["fio"]) != key:
            continue
        # student_from_dict нормализует поля (gpa -> float) и валидирует
        # итоговую запись — битые данные в файл не попадут.
        candidate = dict(row)
        candidate.update(fields)
        students[index] = student_from_dict(candidate)
        save_students(path, students)
        return True
    return False


def stats(path) -> dict:
    """★ Статистика по группе: количество, GPA, распределение, топ-5.

    Пустое хранилище даёт ``count = 0``, ``min_gpa/max_gpa/avg_gpa = None``,
    пустые ``groups`` и ``top_5_students``.
    """
    students = load_students(path)
    if not students:
        return {
            "count": 0,
            "min_gpa": None,
            "max_gpa": None,
            "avg_gpa": None,
            "groups": {},
            "top_5_students": [],
        }

    gpas = [float(row["gpa"]) for row in students]
    groups = {}
    for row in students:
        groups[row["group"]] = groups.get(row["group"], 0) + 1

    top = sorted(students, key=lambda row: (-row["gpa"], row["fio"]))[:TOP_N]
    return {
        "count": len(students),
        "min_gpa": min(gpas),
        "max_gpa": max(gpas),
        "avg_gpa": sum(gpas) / len(gpas),
        "groups": dict(sorted(groups.items())),
        "top_5_students": [
            {"fio": row["fio"], "gpa": row["gpa"]} for row in top
        ],
    }

