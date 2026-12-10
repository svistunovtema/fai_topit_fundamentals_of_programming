from collections.abc import Iterator
from dataclasses import dataclass


@dataclass(frozen=True)
class Submission:
    """Хранит данные одной попытки сдачи лабораторной работы."""

    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""

    def __post_init__(self) -> None:
        """Проверяет идентификаторы, номер попытки и балл."""
        if not self.student_id.strip() or not self.laboratory_id.strip():
            raise ValueError("Идентификаторы студента и работы должны быть непустыми.")
        if self.attempt <= 0:
            raise ValueError("Номер попытки должен быть положительным.")
        if not 0 <= self.score <= 100:
            raise ValueError("Балл должен быть от 0 до 100.")






class Student:
    """Хранит имя студента и его попытки сдачи."""

    def __init__(self, student_id: str, name: str) -> None:
        """Создаёт студента с пустым списком работ."""
        if not self.is_valid_id(student_id):
            raise ValueError("Идентификатор студента должен быть непустым.")

        self.student_id = student_id
        self.name = name
        self._submissions: list[Submission] = []

    @classmethod
    def from_full_name(cls, student_id: str, full_name: str) -> "Student":
        """Создаёт студента, убирая лишние пробелы из имени."""
        return cls(student_id, " ".join(full_name.split()))

    @staticmethod
    def is_valid_id(student_id: str) -> bool:
        """Проверяет, что идентификатор содержит хотя бы один непробельный символ."""
        return bool(student_id.strip())

    def add_submission(self, submission: Submission) -> None:
        """Добавляет работу, принадлежащую этому студенту."""
        if submission.student_id != self.student_id:
            raise ValueError("Работа принадлежит другому студенту.")
        self._submissions.append(submission)

    @property
    def submissions(self) -> tuple[Submission, ...]:
        """Возвращает работы в порядке добавления."""
        return tuple(self._submissions)

    @property
    def average_score(self) -> float:
        """Возвращает средний балл по всем попыткам или 0.0."""
        if not self._submissions:
            return 0.0
        return sum(work.score for work in self._submissions) / len(self._submissions)

    def best_score(self, laboratory_id: str) -> float | None:
        """Возвращает лучший балл за лабораторную или None, если попыток нет."""
        scores = (
            work.score
            for work in self._submissions
            if work.laboratory_id == laboratory_id
        )
        return max(scores, default=None)

    def sorted_submissions(self) -> list[Submission]:
        """Возвращает работы по возрастанию номера попытки и балла."""
        return sorted(self._submissions, key=lambda work: (work.attempt, work.score))

    def __len__(self) -> int:
        """Возвращает количество попыток."""
        return len(self._submissions)

    def __iter__(self) -> Iterator[Submission]:
        """Возвращает итератор по работам в порядке добавления."""
        return iter(self._submissions)

    def __str__(self) -> str:
        """Возвращает имя и идентификатор студента."""
        return f"{self.name} ({self.student_id})"

    def __repr__(self) -> str:
        """Возвращает отладочное представление студента."""
        return f"Student(student_id={self.student_id!r}, name={self.name!r})"





class Course:
    """Хранит зарегистрированных студентов и принимает их работы."""

    def __init__(self) -> None:
        """Создаёт пустой курс."""
        self._students: dict[str, Student] = {}

    def add_student(self, student: Student) -> None:
        """Регистрирует студента с уникальным идентификатором."""
        if student.student_id in self._students:
            raise ValueError("Студент с таким идентификатором уже зарегистрирован.")
        self._students[student.student_id] = student

    def get_student(self, student_id: str) -> Student:
        """Возвращает студента по идентификатору или вызывает KeyError."""
        return self._students[student_id]

    def submit(self, submission: Submission) -> None:
        """Добавляет работу указанному в ней студенту."""
        student = self.get_student(submission.student_id)
        student.add_submission(submission)

    def top_students(self, limit: int = 3) -> list[Student]:
        """Возвращает до limit студентов по убыванию среднего балла."""
        if limit < 0:
            raise ValueError("Лимит должен быть неотрицательным.")
        return sorted(
            self._students.values(),
            key=lambda student: student.average_score,
            reverse=True,
        )[:limit]

    def __contains__(self, student_id: object) -> bool:
        """Проверяет, зарегистрирован ли студент с таким идентификатором."""
        return isinstance(student_id, str) and student_id in self._students

    def __len__(self) -> int:
        """Возвращает количество зарегистрированных студентов."""
        return len(self._students)

    def __iter__(self) -> Iterator[Student]:
        """Возвращает итератор по зарегистрированным студентам."""
        return iter(self._students.values())



if __name__ == "__main__":
    print("Submission")
    work = Submission("s1", "lab_1", 2, 90.0)
    print(work)
    print(work == Submission("s1", "lab_1", 2, 90.0))

    try:
        Submission("s1", "lab_1", 1, 101.0)
    except ValueError as error:
        print(error)

    print("\nStudent")
    student = Student.from_full_name("s1", "  Анна   Иванова  ")
    student.add_submission(work)
    student.add_submission(Submission("s1", "lab_1", 1, 70.0))
    student.add_submission(Submission("s1", "lab_2", 1, 60.0))

    print(str(student))
    print(repr(student))
    print("Корректный идентификатор", Student.is_valid_id("s1"))
    print("Количество попыток", len(student))
    print("Средний балл", round(student.average_score, 2))
    print("Лучший балл за lab_1", student.best_score("lab_1"))
    print("После сортировки", [(work.attempt, work.score)
                               for work in student.sorted_submissions()])
    print("Порядок добавления", [(work.attempt, work.score) for work in student])
    print("Кортеж работ", student.submissions)

    print("\nCourse")
    course = Course()
    course.add_student(student)
    course.add_student(Student("s2", "Иван Петров"))
    course.submit(Submission("s2", "lab_1", 1, 95.0))

    print("Студент s2 зарегистрирован", "s2" in course)
    print("Найденный студент", course.get_student("s2"))
    print("Количество студентов", len(course))
    print("Порядок регистрации", [person.name for person in course])
    print("Лидеры", [person.name for person in course.top_students()])