from abc import ABC, abstractmethod
from collections import Counter
from collections.abc import Callable, Iterable, Iterator
from datetime import datetime, timezone
from statistics import mean
from typing import TypeVar

from task_4 import Course, Student, Submission


class CourseEvent(ABC):
    """Задаёт общий интерфейс событий курса."""

    def __init__(self) -> None:
        """Записывает время создания события."""
        self.created_at = datetime.now(timezone.utc)

    @property
    @abstractmethod
    def student_id(self) -> str:
        """Возвращает идентификатор студента."""

    @abstractmethod
    def describe(self) -> str:
        """Возвращает текстовое описание события."""


class SubmissionEvent(CourseEvent):
    """Представляет сдачу лабораторной работы."""

    def __init__(self, submission: Submission) -> None:
        """Сохраняет данные попытки сдачи."""
        super().__init__()
        self.submission = submission

    @property
    def student_id(self) -> str:
        """Берёт идентификатор студента из попытки сдачи."""
        return self.submission.student_id

    def describe(self) -> str:
        """Описывает сданную работу, номер попытки и балл."""
        work = self.submission
        return (
            f"{self.student_id} сдал {work.laboratory_id}, "
            f"попытка {work.attempt}, балл {work.score:g}"
        )


class AttendanceEvent(CourseEvent):
    """Представляет посещение занятия."""

    def __init__(self, student_id: str, lesson: str) -> None:
        """Сохраняет идентификатор студента и название занятия."""
        super().__init__()
        self._student_id = student_id
        self.lesson = lesson

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор посетившего занятие студента."""
        return self._student_id

    def describe(self) -> str:
        """Описывает посещение занятия."""
        return f"{self.student_id} посетил занятие «{self.lesson}»"


class CommentEvent(CourseEvent):
    """Представляет текстовую обратную связь."""

    def __init__(self, student_id: str, text: str) -> None:
        """Сохраняет идентификатор студента и текст комментария."""
        super().__init__()
        self._student_id = student_id
        self.text = text

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор получателя комментария."""
        return self._student_id

    def describe(self) -> str:
        """Возвращает текст обратной связи с идентификатором студента."""
        return f"{self.student_id} получил комментарий «{self.text}»"




#практическое расширение
class DeadlineEvent(CourseEvent):
    """Хранит срок сдачи лабораторной работы."""

    def __init__(
        self, student_id: str, laboratory_id: str, due_at: datetime
    ) -> None:
        """Сохраняет студента, лабораторную и срок сдачи."""
        super().__init__()
        self._student_id = student_id
        self.laboratory_id = laboratory_id
        self.due_at = due_at

    @property
    def student_id(self) -> str:
        """Возвращает идентификатор студента."""
        return self._student_id

    def describe(self) -> str:
        """Возвращает описание срока сдачи."""
        deadline = self.due_at.isoformat(timespec="minutes")
        return f"{self.student_id}: сдать {self.laboratory_id} до {deadline}"






#Журнал, временная шкала и ScoreView
E = TypeVar("E", bound=CourseEvent)


class CourseJournal:
    """Хранит события курса в порядке добавления."""

    def __init__(self) -> None:
        """Создаёт пустой журнал."""
        self._events: list[CourseEvent] = []

    def add_event(self, event: CourseEvent) -> None:
        """Добавляет событие в конец журнала."""
        self._events.append(event)

    def __len__(self) -> int:
        """Возвращает количество событий."""
        return len(self._events)

    def __iter__(self) -> Iterator[CourseEvent]:
        """Возвращает итератор по событиям в порядке добавления."""
        return iter(self._events)

    def __getitem__(self, index: int | slice) -> CourseEvent | list[CourseEvent]:
        """Возвращает событие по индексу или новый список по срезу."""
        return self._events[index]

    def __str__(self) -> str:
        """Возвращает краткое описание журнала."""
        return f"Журнал курса, всего событий: {len(self)}"

    def __repr__(self) -> str:
        """Возвращает имя класса и количество событий."""
        return f"CourseJournal(event_count={len(self)})"

    def events_for_student(self, student_id: str) -> Iterator[CourseEvent]:
        """Выдаёт события указанного студента."""
        for event in self:
            if event.student_id == student_id:
                yield event

    def events_by_type(self, event_type: type[E]) -> Iterator[E]:
        """Выдаёт события указанного класса и его наследников."""
        for event in self:
            if isinstance(event, event_type):
                yield event

    def summary(self) -> dict[str, int | dict[str, int]]:
        """Возвращает общее число событий и количество по типам."""
        counts = Counter(type(event).__name__ for event in self)
        return {"total": len(self), "by_type": dict(counts)}


def render_timeline(events: Iterable[CourseEvent]) -> str:
    """Формирует временную шкалу в порядке переданных событий."""
    return "\n".join(
        f"{event.created_at.isoformat(timespec='seconds')} | {event.describe()}"
        for event in events
    )





#практическое расширение
class FilteredJournalView:
    """Выдаёт события журнала, подходящие под условие."""

    def __init__(
        self, journal: CourseJournal, predicate: Callable[[CourseEvent], bool]
    ) -> None:
        """Сохраняет журнал и функцию проверки."""
        self._journal = journal
        self._predicate = predicate

    def __iter__(self) -> Iterator[CourseEvent]:
        """При каждом обходе выдаёт подходящие события по одному."""
        for event in self._journal:
            if self._predicate(event):
                yield event


def is_deadline(event: CourseEvent) -> bool:
    """Проверяет, является ли событие сроком сдачи."""
    return isinstance(event, DeadlineEvent)




class ScoreView:
    """Позволяет лениво и многократно обходить баллы за сдачи."""

    def __init__(self, journal: CourseJournal) -> None:
        """Сохраняет ссылку на журнал."""
        self._journal = journal

    def __iter__(self) -> Iterator[float]:
        """При каждом обходе создаёт генератор баллов за сдачи."""
        for event in self._journal.events_by_type(SubmissionEvent):
            yield event.submission.score








if __name__ == "__main__":
    course = Course()
    for student in (
        Student("s1", "Анна Иванова"),
        Student("s2", "Иван Петров"),
        Student("s3", "Мария Соколова"),
    ):
        course.add_student(student)

    journal = CourseJournal()

    for event in (
        AttendanceEvent("s1", "Итераторы"),
        AttendanceEvent("s2", "Итераторы"),
        AttendanceEvent("s3", "Генераторы"),
        SubmissionEvent(Submission("s1", "lab_1", 1, 70.0)),
        CommentEvent("s1", "Добавь проверку граничных случаев"),
        SubmissionEvent(Submission("s1", "lab_1", 2, 90.0)),
        SubmissionEvent(Submission("s2", "lab_1", 1, 80.0)),
        SubmissionEvent(Submission("s3", "lab_1", 1, 100.0)),
        CommentEvent("s2", "Проверки пройдены"),
        CommentEvent("s3", "Работа принята"),
    ):
        journal.add_event(event)

    for event in journal.events_by_type(SubmissionEvent):
        course.submit(event.submission)

    print("Студентов", len(course))
    print("Попыток Анны", len(course.get_student("s1")))
    print("Событий", len(journal))
    print(str(journal))
    print(repr(journal))
    print("Первое событие", journal[0].describe())
    print("Сводка", journal.summary())

    print("\nСобытия студента s1")
    for event in journal.events_for_student("s1"):
        print(event.describe())

    print("\nТолько посещения")
    for event in journal.events_by_type(AttendanceEvent):
        print(event.describe())

    print("\nСрез журнала")
    for event in journal[3:6]:
        print(event.describe())

    print("\nВременная шкала")
    print(render_timeline(journal))

    scores = ScoreView(journal)
    print("\nСредний балл", mean(scores))
    print("Минимальный балл", min(scores))
    print("Максимальный балл", max(scores))





    #проверка для практического расширения
    student_id = "s1"
    due_at = datetime(2026, 12, 20, 18, tzinfo=timezone.utc)
    journal.add_event(DeadlineEvent(student_id, "lab_2", due_at))

    deadlines = FilteredJournalView(journal, is_deadline)
    student_events = FilteredJournalView(
        journal, lambda event: event.student_id == student_id
    )

    print("Сроки сдачи, первый обход")
    print(render_timeline(deadlines))

    print("Сроки сдачи, второй обход")
    print(render_timeline(deadlines))

    print("События студента s1")
    print(render_timeline(student_events))