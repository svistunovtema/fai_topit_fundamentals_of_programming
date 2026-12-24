import pytest
from course_tracker.models import Student, Lab, Submission
from course_tracker.exceptions import ValidationError


def test_student():
    s = Student("s", "Анна", "P")
    assert s.student_id == "s"
    assert s.full_name == "Анна"
    assert s.active


def test_invalid_student():
    with pytest.raises(ValidationError):
        Student("", "Анна", "P")
    with pytest.raises(ValidationError):
        Student("s", " ", "P")
    with pytest.raises(ValidationError):
        Student("s 1", "Анна", "P")


def test_lab():
    lab = Lab("l", "Типы", 100, "2026-10-15", {" Python ", "python"})
    assert lab.tags == {"python"}
    assert lab.max_score == 100


def test_bad_attempt():
    with pytest.raises(ValidationError):
        Submission("s", "l", 0, 10)
