from contextlib import contextmanager
from copy import deepcopy
from statistics import mean
from .models import Submission, check
from .exceptions import DuplicateError, MissingError


class Course:
    def __init__(self):
        self.students = {}
        self.labs = {}
        self.submissions = []

    def __len__(self):
        return len(self.students)

    def __iter__(self):
        return iter(self.students.values())

    def add_student(self, student):
        if student.student_id in self.students:
            raise DuplicateError("Студент уже зарегистрирован")
        self.students[student.student_id] = student

    def add_lab(self, lab):
        if lab.laboratory_id in self.labs:
            raise DuplicateError("Работа уже существует")
        self.labs[lab.laboratory_id] = lab

    def student(self, sid):
        if sid not in self.students:
            raise MissingError("Студент не найден")
        return self.students[sid]

    def lab(self, lid):
        if lid not in self.labs:
            raise MissingError("Работа не найдена")
        return self.labs[lid]

    def search(self, query="", order="name"):
        keys = {"name": "full_name", "group": "group", "id": "student_id"}
        check(order in keys, "Сортировка: name, group, id")
        found = [
            s
            for s in self
            if query.strip().casefold()
            in f"{s.full_name} {s.group} {s.student_id}".casefold()
        ]
        return sorted(found, key=lambda s: getattr(s, keys[order]).casefold())

    def search_labs(self, query=""):
        for lab in self.labs.values():
            if any(
                query.strip().casefold() in x.casefold()
                for x in (lab.title, lab.description, *lab.tags)
            ):
                yield lab

    def history(self, sid):
        self.student(sid)
        return (a for a in self.submissions if a.student_id == sid)

    def submit(
        self,
        sid,
        lid,
        score,
        comment="",
        status="submitted",
        created=None,
        attempt=None,
        loading=False,
    ):
        student = self.student(sid)
        check(loading or student.active, "Студент неактивен")
        check(0 <= score <= self.lab(lid).max_score, "Балл вне диапазона")
        number = 1 + sum(a.laboratory_id == lid for a in self.history(sid))
        check(attempt is None or attempt == number, "Нарушена нумерация")
        item = Submission(sid, lid, number, score, comment, status)
        if created:
            item.created = created
            item.__post_init__()
        self.submissions.append(item)
        return item

    def review(self, sid, lid, number, status, reason=""):
        check(status in ("accepted", "rejected"), "Неверный статус")
        for a in self.history(sid):
            if a.laboratory_id == lid and a.attempt == number:
                a.status = status
                if reason:
                    a.comment += " | " + reason
                return
        raise MissingError("Попытка не найдена")

    def missing(self, sid):
        done = {a.laboratory_id for a in self.history(sid) if a.status == "accepted"}
        return [lid for lid in self.labs if lid not in done]

    def stats(self, sid=None, lid=None):
        if lid is not None:
            self.lab(lid)
        rows = self.history(sid) if sid is not None else self.submissions
        rows = [a for a in rows if lid is None or a.laboratory_id == lid]
        best = max(rows, key=lambda a: a.score, default=None)
        bins = [0] * 4
        for a in rows:
            percent = a.score / self.lab(a.laboratory_id).max_score
            bins[min(3, int(percent * 4))] += 1
        return len(rows), best, mean(a.score for a in rows) if rows else None, bins

    def ranking(self, n):
        check(n > 0, "Введите положительное число")
        points = []
        for s in self:
            best = {}
            for a in self.history(s.student_id):
                if a.status == "accepted":
                    key = a.laboratory_id
                    best[key] = max(best.get(key, 0), a.score)
            points.append((sum(best.values()), s.student_id))
        points.sort(key=lambda pair: -pair[0])
        if len(points) <= n:
            return points
        return [pair for pair in points if pair[0] >= points[n - 1][0]]

    def report_rows(self):
        for a in self.submissions:
            yield f"{a.student_id} {a.laboratory_id} №{a.attempt} {a.score} {a.status}"


class Session:
    def __init__(self, course):
        self.course = course
        self.previous = None
        self.snapshot = None

    @contextmanager
    def transaction(self):
        before = deepcopy(self.course)
        try:
            yield
        except BaseException:
            self.course = before
            raise
        if vars(before) != vars(self.course):
            self.previous = before

    def undo(self):
        check(self.previous is not None, "Нет изменений")
        self.course = self.previous
        self.previous = None

    def restore(self):
        check(self.snapshot is not None, "Нет снимка")
        self.course = deepcopy(self.snapshot)


def report(c, sid=None, lid=None):
    count, best, avg, bins = c.stats(sid, lid)
    lines = []
    if sid is not None:
        missing = c.missing(sid)
        lines.extend(
            [
                c.student(sid).full_name,
                f"Выполнено работ: {len(c.labs)-len(missing)}/{len(c.labs)}",
                "Не сданы: " + (", ".join(missing) or "нет"),
            ]
        )
    elif lid is not None:
        lines.append(c.lab(lid).title)
    else:
        lines.append(f"Студентов: {len(c)}")
        for s in c:
            lines.append(
                f"{s.student_id}: {len(c.labs)-len(c.missing(s.student_id))}/{len(c.labs)}"
            )
    lines.append(f"Попыток: {count}")
    if best:
        lines.append(
            f"Лучший результат: {best.score:.2f}/{c.lab(best.laboratory_id).max_score:g}"
        )
        lines.append(f"Средний результат: {avg:.2f}")
    lines.append(f"По диапазонам [0,25), [25,50), [50,75), [75,100] %: {bins}")
    return "\n".join(lines)
