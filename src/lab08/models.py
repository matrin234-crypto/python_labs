"""Модель Student как запись-словарь без классов (ЛР8).

Запись Student — это ``dict`` с фиксированным набором ключей ``STUDENT_FIELDS``::

    {"fio": str, "birthdate": "YYYY-MM-DD", "group": str, "gpa": float}

Все функции, которые «меняют» запись, возвращают новую запись, а исходную
не трогают: два имени могут указывать на один словарь (см. ЛР3).

Пример::

    >>> s = make_student("Иванов Иван Иванович", "2007-05-14", "БИВТ-26-6-1", 4.3)
    >>> student_age(s, today=date(2026, 5, 14))
    19
    >>> format_student(s, today=date(2026, 5, 14))
    'Иванов И.И. (БИВТ-26-6-1), 19 лет, GPA 4.30'
"""

import math
import re
from datetime import date

# Перечень ключей записи Student. Любая функция может на него положиться.
STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")

# Строгий формат даты: ровно YYYY-MM-DD (date.fromisoformat принимает и другие формы).
_DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _check_text_field(name: str, value) -> str:
    """Проверяет строковое поле и возвращает его без пробелов по краям."""
    if not isinstance(value, str):
        raise ValueError(
            f"{name}: ожидалась строка, получено {type(value).__name__}: {value!r}"
        )
    stripped = value.strip()
    if not stripped:
        raise ValueError(f"{name}: пустая строка")
    return stripped


def _check_birthdate(value, *, today: date | None = None) -> str:
    """Проверяет формат YYYY-MM-DD и существование даты; возвращает строку как есть."""
    if not isinstance(value, str):
        raise ValueError(
            f"birthdate: ожидалась строка, получено {type(value).__name__}: {value!r}"
        )
    if not _DATE_PATTERN.fullmatch(value):
        raise ValueError(
            f"birthdate: ожидался формат YYYY-MM-DD, получено {value!r}"
        )
    try:
        parsed = date.fromisoformat(value)
    except ValueError as error:
        # Сюда попадают 2003-02-30, 2007-13-01 и т. п.: формат верный, даты нет.
        raise ValueError(
            f"birthdate: {value!r} — несуществующая дата ({error})"
        ) from error
    reference = today or date.today()
    if parsed > reference:
        raise ValueError(
            f"birthdate: дата {value!r} находится в будущем "
            f"(сегодня {reference.isoformat()})"
        )
    return value


def _check_gpa(value) -> float:
    """Проверяет, что gpa — число (не bool) из диапазона 0…5, и возвращает float."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(
            f"gpa: ожидалось число (int или float, не bool), "
            f"получено {type(value).__name__}: {value!r}"
        )
    number = float(value)
    if not math.isfinite(number) or not 0 <= number <= 5:
        raise ValueError(f"gpa: ожидалось 0 <= gpa <= 5, получено {value!r}")
    return number


def _coerce_gpa(value) -> float:
    """Приводит gpa к float; числовые строки (в т. ч. с запятой) допустимы."""
    if isinstance(value, str):
        text = value.strip().replace(",", ".")
        try:
            value = float(text)
        except ValueError as error:
            raise ValueError(
                f"gpa: строку {value!r} не удалось привести к float"
            ) from error
    return _check_gpa(value)


def make_student(fio, birthdate, group, gpa) -> dict:
    """Конструктор записи Student: проверяет каждое поле и собирает словарь.

    >>> make_student("Иванов Иван Иванович", "2007-05-14", "БИВТ-26-6-1", 4)
    {'fio': 'Иванов Иван Иванович', 'birthdate': '2007-05-14', 'group': 'БИВТ-26-6-1', 'gpa': 4.0}
    """
    rec = {
        "fio": _check_text_field("fio", fio),
        "birthdate": _check_birthdate(birthdate),
        "group": _check_text_field("group", group),
        "gpa": _check_gpa(gpa),
    }
    validate_student(rec)
    return rec


def validate_student(rec: dict) -> None:
    """Проверяет готовую запись Student; при ошибке — ValueError с именем поля.

    Проверяется ровно набор ключей (ничего лишнего, ничего пропущенного)
    и значение каждого поля. Возвращает None.
    """
    if not isinstance(rec, dict):
        raise ValueError(
            f"student: ожидался dict, получено {type(rec).__name__}: {rec!r}"
        )

    missing = [field for field in STUDENT_FIELDS if field not in rec]
    extra = [key for key in rec if key not in STUDENT_FIELDS]
    if missing or extra:
        raise ValueError(
            "student: неверный набор ключей; "
            f"ожидалось ровно {STUDENT_FIELDS}; "
            f"не хватает {missing or '—'}, лишние {extra or '—'}"
        )

    _check_text_field("fio", rec["fio"])
    _check_birthdate(rec["birthdate"])
    _check_text_field("group", rec["group"])
    _check_gpa(rec["gpa"])


def student_age(rec: dict, today: date | None = None) -> int:
    """Полных лет на дату today (по умолчанию date.today()).

    Родившийся 2007-09-20 на 2026-09-19 ещё не отметил день рождения:
    >>> student_age(make_student("Петров Пётр", "2007-09-20", "БИВТ-26-6-1", 4.0),
    ...             today=date(2026, 9, 19))
    18
    """
    validate_student(rec)
    born = date.fromisoformat(rec["birthdate"])
    if today is None:
        today = date.today()
    if type(today) is not date:
        raise ValueError(
            f"today: ожидалась datetime.date, получено {type(today).__name__}: {today!r}"
        )
    if today < born:
        raise ValueError(
            f"today: дата {today.isoformat()} раньше дня рождения {born.isoformat()}"
        )
    before_birthday = (today.month, today.day) < (born.month, born.day)
    return today.year - born.year - int(before_birthday)


def _years_word(years: int) -> str:
    """Согласование слова «год» с числом: 1 год, 2 года, 5 лет."""
    if years % 10 == 1 and years % 100 != 11:
        return "год"
    if years % 10 in (2, 3, 4) and years % 100 not in (12, 13, 14):
        return "года"
    return "лет"


def _short_name(fio: str) -> str:
    """«Иванов Иван Иванович» -> «Иванов И.И.» (инициалы как в ЛР1)."""
    parts = fio.split()
    surname = parts[0]
    initials = "".join(part[0].upper() + "." for part in parts[1:])
    return f"{surname} {initials}".strip()


def format_student(rec: dict, *, today: date | None = None) -> str:
    """Красивый вывод записи: ``Иванов И.И. (БИВТ-26-6-1), 19 лет, GPA 4.30``."""
    validate_student(rec)
    age = student_age(rec, today)
    return (
        f"{_short_name(rec['fio'].strip())} ({rec['group'].strip()}), "
        f"{age} {_years_word(age)}, GPA {float(rec['gpa']):.2f}"
    )


def student_to_dict(rec: dict) -> dict:
    """Возвращает копию записи (не тот же самый объект) для сериализации.

    Копия нужна, чтобы json/изменения не могли случайно поменять исходную
    запись: два имени на один словарь — классическая ошибка из ЛР3.
    """
    validate_student(rec)
    return {
        "fio": rec["fio"],
        "birthdate": rec["birthdate"],
        "group": rec["group"],
        "gpa": float(rec["gpa"]),
    }


def student_from_dict(d: dict) -> dict:
    """Десериализация: берёт из словаря ровно нужные ключи и валидирует запись.

    Лишние ключи игнорируются, gpa приводится к float (в CSV он приходит
    строкой). Пропущенные ключи или неверные значения — ValueError.
    """
    if not isinstance(d, dict):
        raise ValueError(
            f"student: ожидался dict, получено {type(d).__name__}: {d!r}"
        )
    missing = [field for field in STUDENT_FIELDS if field not in d]
    if missing:
        raise ValueError(f"student: в записи нет полей {missing}")

    rec = {
        "fio": _check_text_field("fio", d["fio"]),
        "birthdate": _check_birthdate(d["birthdate"]),
        "group": _check_text_field("group", d["group"]),
        "gpa": _coerce_gpa(d["gpa"]),
    }
    validate_student(rec)
    return rec


def update_student(rec: dict, **fields) -> dict:
    """★ Возвращает новую запись с изменёнными полями; исходная не меняется.

    Неизвестный ключ — KeyError, неверное значение — ValueError.

    >>> s1 = make_student("Иванов Иван Иванович", "2007-05-14", "БИВТ-26-6-1", 4.3)
    >>> s2 = update_student(s1, gpa=4.8)
    >>> s1["gpa"]
    4.3
    """
    validate_student(rec)
    unknown = [key for key in fields if key not in STUDENT_FIELDS]
    if unknown:
        raise KeyError(
            f"update_student: неизвестные поля {unknown}; "
            f"допустимые поля: {STUDENT_FIELDS}"
        )

    candidate = student_to_dict(rec)
    candidate.update(fields)
    # student_from_dict нормализует поля (gpa -> float, строки -> strip)
    # и валидирует итоговую запись.
    return student_from_dict(candidate)
