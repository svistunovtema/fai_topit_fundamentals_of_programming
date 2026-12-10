class StepRangeIterator:
    """Выдаёт целые числа заданного диапазона по одному."""

    def __init__(self, start: int, stop: int, step: int) -> None:
        """Сохраняет начальную позицию, границу и шаг."""
        self._current = start
        self._stop = stop
        self._step = step

    def __iter__(self) -> "StepRangeIterator":
        """Возвращает этот итератор."""
        return self

    def __next__(self) -> int:
        """Возвращает очередное число или вызывает StopIteration."""
        if self._step > 0 and self._current >= self._stop:
            raise StopIteration

        if self._step < 0 and self._current <= self._stop:
            raise StopIteration

        value = self._current
        self._current += self._step
        return value


class StepRange:
    """Представляет последовательность целых чисел с заданным шагом."""

    def __init__(self, start: int, stop: int, step: int) -> None:
        """Сохраняет параметры последовательности."""
        if step == 0:
            raise ValueError("Шаг не может быть равен нулю.")

        self._start = start
        self._stop = stop
        self._step = step

    def __iter__(self) -> StepRangeIterator:
        """Создаёт новый итератор, который начинает обход с начала."""
        return StepRangeIterator(self._start, self._stop, self._step)


    
#практическое расширение
    def __len__(self) -> int:
        """Возвращает количество чисел в диапазоне."""
        if self._step > 0:
            distance = self._stop - self._start
        else:
            distance = self._start - self._stop

        if distance <= 0:
            return 0

        step = abs(self._step)
        return (distance + step - 1) // step

    def __contains__(self, value: object) -> bool:
        """Проверяет, входит ли целое число в диапазон."""
        if not isinstance(value, int):
            return False

        if self._step > 0:
            inside = self._start <= value < self._stop
        else:
            inside = self._stop < value <= self._start

        return inside and (value - self._start) % abs(self._step) == 0

    def __repr__(self) -> str:
        """Возвращает строку с параметрами диапазона."""
        return f"StepRange({self._start}, {self._stop}, {self._step})"







if __name__ == "__main__":
    print(list(StepRange(0, 5, 1)))
    print(list(StepRange(5, 0, -1)))
    print(list(StepRange(0, 0, 1)))
    print(list(StepRange(0, 5, -1)))

    try:
        StepRange(0, 5, 0)
    except ValueError as error:
        print(error)

    numbers = StepRange(2, 11, 3)
    print("Первый обход", list(numbers))
    print("Второй обход", list(numbers))

    first = iter(numbers)
    second = iter(numbers)

    print("Первый", next(first))
    print("Второй", next(second))
    print("Первый", next(first))
    print("Второй", next(second))
    print("Первый", next(first))
    print("Второй", next(second))

#практическое расширение
    numbers = StepRange(2, 11, 4)
    print(repr(numbers), len(numbers), 6 in numbers, 5 in numbers)

    descending = StepRange(5, 0, -2)
    print(len(descending), 3 in descending, 0 in descending)
    print(len(StepRange(0, 5, -1)))

    big = StepRange(0, 1_000_000, 2)
    target = 999_998
    print("Результат __contains__", target in big)

    comparisons = 0
    found = False

    for number in big:
        comparisons += 1
        if number == target:
            found = True
            break

    print("Результат перебора", found)
    print("Сравнений с элементами", comparisons)