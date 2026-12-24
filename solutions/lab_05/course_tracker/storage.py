import csv, json, os
from pathlib import Path
from tempfile import NamedTemporaryFile
from dataclasses import asdict, fields
from .models import Student, Lab, Submission, check
from .services import Course
from .exceptions import CourseError

STATE = Path("data/course.json")


def save(c, path=STATE):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "students": [asdict(s) for s in c],
        "labs": [asdict(lab) | {"tags": sorted(lab.tags)} for lab in c.labs.values()],
        "submissions": [asdict(a) for a in c.submissions],
    }
    with NamedTemporaryFile(
        mode="w", dir=path.parent, encoding="utf8", delete=False
    ) as f:
        temp = Path(f.name)
    try:
        temp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def load():
    c = Course()
    if STATE.exists():
        data = json.loads(STATE.read_text(encoding="utf8"))
        for row in data["students"]:
            c.add_student(Student(**row))
        for row in data["labs"]:
            c.add_lab(Lab(**row))
        for row in data["submissions"]:
            a = Submission(**row)
            c.submit(
                a.student_id,
                a.laboratory_id,
                a.score,
                a.comment,
                a.status,
                a.created,
                a.attempt,
                True,
            )
    return c


def export_csv(c, path):
    path = Path(path)
    check(path.resolve() != STATE.resolve(), "Файл состояния защищён")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf8", newline="") as f:
        writer = csv.DictWriter(f, [x.name for x in fields(Submission)])
        writer.writeheader()
        for a in c.submissions:
            writer.writerow(asdict(a))


def import_csv(c, kind, path):
    check(kind in ("students", "submissions"), "Укажите students или submissions")
    errors = []
    count = 0
    with open(path, encoding="utf-8-sig", newline="") as f:
        header = next(csv.reader(f), [])
        check(header and len(header) == len(set(header)), "Проверьте заголовок")
        for number, line in enumerate(f, 2):
            try:
                values = next(csv.reader([line], strict=True))
                check(len(values) == len(header), "Неверное число полей")
                row = dict(zip(header, values))
                sid = row["student_id"]
                if kind == "students":
                    c.add_student(Student(sid, row["full_name"], row["group"]))
                else:
                    attempt = int(row["attempt"]) if "attempt" in row else None
                    c.submit(
                        sid,
                        row["laboratory_id"],
                        float(row["score"]),
                        row.get("comment", ""),
                        row.get("status", "submitted"),
                        row.get("created"),
                        attempt,
                    )
                count += 1
            except (CourseError, ValueError, KeyError, csv.Error) as e:
                errors.append(f"Строка {number}: {e}")
    return "\n".join([f"Принято: {count}, отклонено: {len(errors)}", *errors])
