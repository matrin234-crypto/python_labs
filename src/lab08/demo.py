"""Демонстрация ЛР8: запись Student, валидация, JSON и CSV.

Запуск из корня проекта::

    python -m src.lab08.demo

Скрипт воспроизводит требования задания: корректные записи «туда-обратно»,
запись с неверной датой, запись с gpa = 7, политики strict/skip и ★ CSV.
Дата для возраста зафиксирована, чтобы вывод не зависел от дня запуска.
"""

from datetime import date
from pathlib import Path

from src.lab08.models import (
    STUDENT_FIELDS,
    format_student,
    make_student,
    student_age,
    student_to_dict,
    update_student,
    validate_student,
)
from src.lab08.serialize import (
    students_from_csv,
    students_from_json,
    students_to_json,
)

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data" / "lab08"
DEMO_TODAY = date(2026, 9, 19)

# Счётчик выполненных проверок — чтобы в конце напечатать «OK: N проверок».
_checks = 0


def _check(condition, message):
    """assert с подсчётом: каждая проверка увеличивает общий счётчик."""
    global _checks
    _checks += 1
    assert condition, message


def _records_word(count: int) -> str:
    """Согласование слова «запись» с числом: 1 запись, 2 записи, 5 записей."""
    if count % 10 == 1 and count % 100 != 11:
        return "запись"
    if count % 10 in (2, 3, 4) and count % 100 not in (12, 13, 14):
        return "записи"
    return "записей"


def _expect_error(label, error_type, action):
    """Выполняет action и печатает ожидаемое исключение."""
    try:
        action()
    except error_type as error:
        print(f"  {label}")
        print(f"    -> {type(error).__name__}: {error}")
        _check(True, f"{label}: ожидалась ошибка {error_type.__name__}")
    else:
        raise AssertionError(f"{label}: ожидалась ошибка {error_type.__name__}")


def demo_model():
    """Задание A: конструктор, возраст, формат, копия и ★ update_student."""
    print("\n[1] Модель Student и функции над записью")
    print(f"  STUDENT_FIELDS = {STUDENT_FIELDS}")

    s1 = make_student("Иванов Иван Иванович", "2007-05-14", "БИВТ-26-6-1", 4)
    print(f"  make_student(... gpa=4) = {s1}")
    _check(s1["gpa"] == 4.0 and isinstance(s1["gpa"], float),
           "make_student должен приводить int gpa к float")

    age = student_age(s1, today=DEMO_TODAY)
    print(f"  student_age(s1, today={DEMO_TODAY}) = {age}")
    _check(age == 19, "Иванов на 2026-09-19 должен быть в возрасте 19 лет")

    text = format_student(s1, today=DEMO_TODAY)
    print(f"  format_student(s1) = {text}")
    _check(text == "Иванов И.И. (БИВТ-26-6-1), 19 лет, GPA 4.00",
           f"неожиданный формат: {text}")

    # День рождения ещё не наступил: 2026-09-19, родился 2007-09-20.
    s_birthday = make_student("Смирнов Алексей Викторович", "2007-09-20", "БИВТ-26-6-1", 3.9)
    age_before = student_age(s_birthday, today=date(2026, 9, 19))
    age_after = student_age(s_birthday, today=date(2026, 9, 20))
    print(f"  student_age(..., 2026-09-19) = {age_before}, "
          f"student_age(..., 2026-09-20) = {age_after}")
    _check((age_before, age_after) == (18, 19),
           "возраст должен учитывать, был ли уже день рождения в этом году")

    copy = student_to_dict(s1)
    copy["gpa"] = 5.0
    print(f"  student_to_dict(s1) — копия; после copy['gpa'] = 5.0 у s1 gpa = {s1['gpa']}")
    _check(s1["gpa"] == 4.0, "student_to_dict должен возвращать копию, а не исходный словарь")

    s2 = update_student(s1, gpa=4.8)
    print(f"  update_student(s1, gpa=4.8) = {s2}")
    print(f"  s1 после update_student = {s1}")
    _check(s2["gpa"] == 4.8 and s1["gpa"] == 4.0,
           "update_student не должен менять исходную запись")

    _expect_error("update_student(s1, email='...')", KeyError,
                  lambda: update_student(s1, email="ivanov@example.com"))
    _expect_error("update_student(s1, gpa=7)", ValueError,
                  lambda: update_student(s1, gpa=7))


def demo_validation():
    """Задание A: примеры срабатывания валидации."""
    print("\n[2] Валидация: неверная дата и gpa = 7")
    _expect_error("make_student(..., birthdate='2003-02-30')", ValueError,
                  lambda: make_student("Ошибкина Дата Нетовна", "2003-02-30",
                                       "БИВТ-24-6-2", 4.0))
    _expect_error("make_student(..., birthdate='14.05.2007')", ValueError,
                  lambda: make_student("Форматнов Пётр Иванович", "14.05.2007",
                                       "БИВТ-26-6-2", 4.1))
    _expect_error("make_student(..., gpa=7)", ValueError,
                  lambda: make_student("Семибалов Отличник Петрович", "2006-04-01",
                                       "БИВТ-25-6-1", 7))
    _expect_error("validate_student(запись без group)", ValueError,
                  lambda: validate_student(
                      {"fio": "Безгруппов Борис Борисович",
                       "birthdate": "2005-12-05", "gpa": 3.8}))
    _expect_error("validate_student(запись с лишним ключом)", ValueError,
                  lambda: validate_student(
                      {"fio": "Лишнёв Пётр Петрович", "birthdate": "2005-12-05",
                       "group": "БИВТ-24-6-1", "gpa": 3.8,
                       "email": "petr@example.com"}))
    _expect_error("make_student(..., birthdate в будущем)", ValueError,
                  lambda: make_student("Будущев Иван Петрович", "2999-01-01",
                                       "БИВТ-26-6-1", 4.0))


def demo_json_roundtrip():
    """Задание B: чтение корректного JSON и запись обратно."""
    print("\n[3] Корректные записи: JSON -> list[dict] -> JSON")
    input_path = DATA_DIR / "students_input.json"
    output_path = DATA_DIR / "students_output.json"

    students = students_from_json(input_path)
    print(f"  students_from_json({input_path.name}): "
          f"загружено {len(students)} {_records_word(len(students))}")
    for student in students:
        print(f"    {format_student(student, today=DEMO_TODAY)}")
    _check(len(students) == 4, "в students_input.json должно быть 4 корректные записи")

    students_to_json(students, output_path)
    print(f"  students_to_json(...): сохранено {len(students)} "
          f"{_records_word(len(students))} в {output_path.name}")

    reloaded = students_from_json(output_path)
    print(f"  students_from_json({output_path.name}): "
          f"загружено {len(reloaded)} {_records_word(len(reloaded))}")
    _check(reloaded == students,
           "чтение выходного JSON должно давать те же записи")
    _check(student_to_dict(students[0]) is not students[0],
           "student_to_dict должен вернуть копию")


def demo_bad_records():
    """Задание B: политики strict и skip на students_bad.json."""
    print("\n[4] Битые записи и политики обработки (students_bad.json)")
    bad_path = DATA_DIR / "students_bad.json"

    _expect_error("students_from_json(bad) — политика strict (по умолчанию)",
                  ValueError, lambda: students_from_json(bad_path))

    print("  students_from_json(bad, policy='skip'):")
    good = students_from_json(bad_path, policy="skip")
    print(f"  policy='skip': загружено {len(good)} {_records_word(len(good))}")
    for student in good:
        print(f"    {format_student(student, today=DEMO_TODAY)}")
    _check(len(good) == 2, "из students_bad.json должны пройти ровно 2 записи")


def demo_csv():
    """★ Задание: чтение из CSV, где gpa приходит строкой."""
    print("\n[5] ★ students_from_csv: gpa из CSV приводится к float")
    csv_path = DATA_DIR / "students.csv"
    students = students_from_csv(csv_path)
    print(f"  students_from_csv({csv_path.name}): "
          f"загружено {len(students)} {_records_word(len(students))}")
    for student in students:
        print(f"    {format_student(student, today=DEMO_TODAY)}  "
              f"(type(gpa) = {type(student['gpa']).__name__})")
    _check(len(students) == 3,
           "в students.csv должно быть 3 корректные записи")
    _check(all(isinstance(student["gpa"], float) for student in students),
           "students_from_csv должен привести gpa к float")


if __name__ == "__main__":
    print("=== ДЕМОНСТРАЦИЯ ЛР8: модель Student как словарь ===")
    demo_model()
    demo_validation()
    demo_json_roundtrip()
    demo_bad_records()
    demo_csv()
    print(f"\nOK: {_checks} проверок")
