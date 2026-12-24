import logging, shlex, tracemalloc
from copy import deepcopy
from functools import wraps
from .models import Student, Lab
from .exceptions import CourseError, ValidationError
from .services import Session, report
from .storage import save, load, export_csv, import_csv
from .memory import memory

HELP = """help
student add s001 "Анна Смирнова" P3120
student list [name|group|id]
student show s001
student deactivate s001
student activate s001
student search смир
lab add lab_01 "Базовые типы" 100 2026-10-15 python,types ["Описание"]
lab list
lab show lab_01
lab search python
submit s001 lab_01 87.5 "Первая попытка"
submission accept s001 lab_01 1
submission reject s001 lab_01 1 "Не пройдены проверки"
history s001
report student s001
report group
report lab lab_01
report missing
top 5
import students data/students.csv
import submissions data/submissions.csv
export json exports/report.json
export csv exports/report.csv
save
snapshot create
snapshot restore
undo
memory
memory profile
exit"""


def logged(func):
    @wraps(func)
    def wrapper(session, args):
        try:
            result = func(session, args)
        except Exception as error:
            logging.warning("%s: %s", args[0], error)
            raise
        logging.info("%s OK", args[0])
        return result

    return wrapper


def listing(items):
    return "\n".join(map(str, items)) or "Нет записей"


def change(session, args):
    c = session.course
    match args:
        case ["student", "add", sid, name, group]:
            c.add_student(Student(sid, name, group))
            return f"Студент {sid} добавлен."
        case ["student", action, sid] if action in ("activate", "deactivate"):
            c.student(sid).active = action == "activate"
        case ["lab", "add", lid, title, maximum, deadline, tags, *desc] if (
            len(desc) <= 1
        ):
            c.add_lab(
                Lab(
                    lid,
                    title,
                    float(maximum),
                    deadline,
                    set(tags.split(",")),
                    " ".join(desc),
                )
            )
            return f"Лабораторная работа {lid} добавлена."
        case ["submit", sid, lid, score, *comment] if len(comment) <= 1:
            a = c.submit(sid, lid, float(score), " ".join(comment))
            return f"Сохранена попытка № {a.attempt}."
        case ["submission", "accept", sid, lid, n]:
            c.review(sid, lid, int(n), "accepted")
            return "Попытка принята."
        case ["submission", "reject", sid, lid, n, *reason] if len(reason) <= 1:
            c.review(sid, lid, int(n), "rejected", " ".join(reason))
            return "Попытка отклонена."
        case ["import", kind, path]:
            return import_csv(c, kind, path)
        case ["snapshot", "restore"]:
            session.restore()
        case _:
            raise ValidationError("Неизвестная команда или аргументы. Введите help.")
    return "Готово."


@logged
def execute(session, args):
    c = session.course
    match args:
        case ["help"]:
            return HELP
        case ["exit"] | ["save"]:
            save(c)
            return "Работа завершена." if args == ["exit"] else "Данные сохранены."
        case ["student", "list", *order] if len(order) <= 1:
            return listing(c.search(order=order[0] if order else "name"))
        case ["student", "search", q]:
            return listing(c.search(q))
        case ["student", "show", sid]:
            return c.student(sid)
        case ["lab", "list"]:
            return listing(c.labs.values())
        case ["lab", "search", q]:
            return listing(c.search_labs(q))
        case ["lab", "show", lid]:
            return c.lab(lid)
        case ["history", sid]:
            return listing(c.history(sid))
        case ["report", "student", sid]:
            return report(c, sid=sid)
        case ["report", "lab", lid]:
            return report(c, lid=lid)
        case ["report", "group"]:
            return report(c)
        case ["report", "missing"]:
            return listing(
                f"{s.student_id}: {', '.join(c.missing(s.student_id)) or 'всё сдано'}"
                for s in c
            )
        case ["top", n]:
            return listing(f"{sid}: {score:g}" for score, sid in c.ranking(int(n)))
        case ["export", "json", path]:
            save(c, path)
        case ["export", "csv", path]:
            export_csv(c, path)
        case ["snapshot", "create"]:
            session.snapshot = deepcopy(c)
        case ["undo"]:
            session.undo()
        case ["memory"] | ["memory", "profile"]:
            return memory(c)
        case _:
            with session.transaction():
                return change(session, args)
    return "Готово."


def main():
    logging.basicConfig(
        filename="course.log",
        encoding="utf8",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    tracemalloc.start()
    try:
        session = Session(load())
    except Exception as error:
        print("Ошибка загрузки. Проверьте data/course.json.", error)
        return
    print("CourseTracker 1.0\nВведите help для просмотра команд.")
    while True:
        try:
            try:
                line = input("course-tracker> ")
            except EOFError:
                try:
                    execute(session, ["exit"])
                except OSError as error:
                    print("Ошибка сохранения:", error)
                return
            args = shlex.split(line)
            if args:
                print(execute(session, args))
                if args == ["exit"]:
                    return
        except KeyboardInterrupt:
            print("Отменено.")
        except (CourseError, ValueError, OSError) as error:
            print("Ошибка:", error)
