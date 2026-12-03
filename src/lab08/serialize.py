"""Сериализация записей Student в JSON/CSV и обратно (ЛР8).

Политика обработки битых записей задаётся параметром ``policy``:

* ``"strict"`` (по умолчанию) — первая же битая запись поднимает ValueError
  с номером записи и причиной;
* ``"skip"`` — битые записи пропускаются, в конце в консоль печатается,
  сколько записей пропущено и почему.
"""

import csv
import json
from pathlib import Path

from src.lab08.models import STUDENT_FIELDS, student_from_dict, student_to_dict

DEFAULT_POLICY = "strict"
POLICIES = ("strict", "skip")


def _check_policy(policy: str) -> None:
    """Проверяет, что политика обработки битых записей известна."""
    if policy not in POLICIES:
        raise ValueError(
            f"policy: ожидалось одно из {POLICIES}, получено {policy!r}"
        )


def _collect_records(raw_records, convert, *, policy: str, source: str) -> list[dict]:
    """Применяет convert к каждой записи с учётом выбранной политики."""
    records = []
    skipped = []
    for number, raw in enumerate(raw_records, start=1):
        try:
            records.append(convert(raw))
        except (ValueError, TypeError, KeyError) as error:
            if policy == "strict":
                raise ValueError(
                    f"{source}: запись #{number}: {error}"
                ) from error
            skipped.append((number, str(error)))

    if policy == "skip" and skipped:
        print(f"{source}: пропущено {len(skipped)} из {len(raw_records)} записей:")
        for number, reason in skipped:
            print(f"  - запись #{number}: {reason}")

    return records


def students_to_json(students: list[dict], path) -> None:
    """Сохраняет список записей Student в JSON-массив.

    Формат: ``ensure_ascii=False``, ``indent=2``. Все записи проверяются
    и копируются через ``student_to_dict`` до записи файла, поэтому при
    ошибке файл не остаётся наполовину записанным.
    """
    if not isinstance(students, (list, tuple)):
        raise ValueError(
            f"students: ожидался список записей, "
            f"получено {type(students).__name__}"
        )

    data = [student_to_dict(student) for student in students]
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"

    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")


def _read_json_array(path) -> list:
    """Читает JSON-файл и проверяет, что верхний уровень — массив."""
    source = Path(path)
    if not source.exists():
        raise FileNotFoundError(f"файл не найден: {source}")

    try:
        # utf-8-sig: корректно читает JSON и с BOM (например, сохранённый Excel).
        text = source.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as error:
        raise ValueError(
            f"{source}: файл не является текстом в кодировке UTF-8"
        ) from error

    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise ValueError(f"{source}: некорректный JSON ({error})") from error

    if not isinstance(data, list):
        raise ValueError(
            f"{source}: ожидался JSON-массив, получено {type(data).__name__}"
        )
    return data


def students_from_json(path, *, policy: str = DEFAULT_POLICY) -> list[dict]:
    """Читает JSON-массив записей и прогоняет каждую через student_from_dict.

    По умолчанию политика ``strict``: первая битая запись → ValueError
    с номером записи и причиной. С ``policy="skip"`` битые записи
    пропускаются, а в консоль печатается отчёт.
    """
    _check_policy(policy)
    raw_records = _read_json_array(path)
    return _collect_records(
        raw_records,
        student_from_dict,
        policy=policy,
        source=Path(path).name,
    )


def students_from_csv(path, *, policy: str = DEFAULT_POLICY) -> list[dict]:
    """★ Читает записи Student из CSV с заголовком ``fio,birthdate,group,gpa``.

    ``gpa`` из CSV приходит строкой. Приведение к float делает
    ``student_from_dict`` (через ``_coerce_gpa``), поэтому и JSON,
    и CSV проходят через одну и ту же проверку.
    """
    _check_policy(policy)
    source = Path(path)
    if not source.exists():
        raise FileNotFoundError(f"файл не найден: {source}")

    try:
        with source.open("r", encoding="utf-8-sig", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            fieldnames = reader.fieldnames
            if fieldnames is None:
                raise ValueError(f"{source}: пустой CSV без заголовка")
            missing = [field for field in STUDENT_FIELDS if field not in fieldnames]
            if missing:
                raise ValueError(
                    f"{source}: в заголовке CSV нет колонок {missing}; "
                    f"ожидался заголовок {','.join(STUDENT_FIELDS)}"
                )
            raw_records = list(reader)
    except UnicodeDecodeError as error:
        raise ValueError(
            f"{source}: файл не является текстом в кодировке UTF-8"
        ) from error

    return _collect_records(
        raw_records,
        student_from_dict,
        policy=policy,
        source=source.name,
    )
