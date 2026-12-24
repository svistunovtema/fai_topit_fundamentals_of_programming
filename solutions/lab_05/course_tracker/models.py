from dataclasses import dataclass, field
from datetime import date, datetime
from math import isfinite
from .exceptions import ValidationError


def check(condition, message):
    if not condition:
        raise ValidationError(message)


def today():
    return date.today().isoformat()


@dataclass
class Student:
    student_id: str
    full_name: str
    group: str
    registered: str = field(default_factory=today)
    active: bool = True

    def __post_init__(self):
        check(
            self.student_id and not any(c.isspace() for c in self.student_id),
            "Некорректный ID",
        )
        self.full_name = self.full_name.strip()
        check(self.full_name and self.group.strip(), "Укажите имя и группу")
        date.fromisoformat(self.registered)
        check(type(self.active) is bool, "Некорректная активность")


@dataclass
class Lab:
    laboratory_id: str
    title: str
    max_score: float
    deadline: str
    tags: set[str]
    description: str = ""

    def __post_init__(self):
        check(
            self.laboratory_id.strip() and self.title.strip(), "Укажите ID и название"
        )
        check(isfinite(self.max_score) and self.max_score > 0, "Неверный максимум")
        date.fromisoformat(self.deadline)
        self.tags = {tag.strip().casefold() for tag in self.tags}
        check("" not in self.tags, "Пустой тег")


@dataclass
class Submission:
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""
    status: str = "submitted"
    created: str = field(default_factory=lambda: datetime.now().isoformat())

    def __post_init__(self):
        check(type(self.attempt) is int and self.attempt > 0, "Неверный номер")
        check(isfinite(self.score) and self.score >= 0, "Неверный балл")
        check(self.status in ("submitted", "accepted", "rejected"), "Неверный статус")
        datetime.fromisoformat(self.created)
