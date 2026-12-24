import pytest
from course_tracker.models import Student, Lab
from course_tracker.services import Course, Session
from course_tracker.exceptions import DuplicateError, ValidationError


def example():
    c = Course()
    c.add_student(Student("s", "Анна", "P"))
    c.add_lab(Lab("l", "Типы", 100, "2026-10-15", {"python"}))
    return c


def test_duplicate():
    with pytest.raises(DuplicateError):
        example().add_student(Student("s", "Иван", "P"))


def test_range():
    c = example()
    for score in [-1, 101, float("nan")]:
        with pytest.raises(ValidationError):
            c.submit("s", "l", score)
    assert c.submissions == []


def test_best():
    c = example()
    c.submit("s", "l", 90)
    assert c.submit("s", "l", 60).attempt == 2
    assert c.stats("s")[1].score == 90


def test_average():
    c = example()
    c.submit("s", "l", 87.5)
    c.submit("s", "l", 90)
    assert c.stats("s")[2] == pytest.approx(88.75)


def test_missing():
    c = example()
    c.submit("s", "l", 80)
    assert c.missing("s") == ["l"]
    c.review("s", "l", 1, "accepted")
    assert c.missing("s") == []


def test_tie():
    c = example()
    c.add_student(Student("b", "Борис", "P"))
    for sid in ["s", "b"]:
        c.submit(sid, "l", 70, status="accepted")
    assert len(c.ranking(1)) == 2


def test_iteration():
    c = example()
    assert next(iter(c)) == next(iter(c))
    assert list(c) == list(c)
    assert c.search(" аНн ")[0].student_id == "s"


def test_rollback():
    session = Session(example())
    with pytest.raises(RuntimeError):
        with session.transaction():
            session.course.lab("l").tags.clear()
            raise RuntimeError()
    assert session.course.lab("l").tags == {"python"}
