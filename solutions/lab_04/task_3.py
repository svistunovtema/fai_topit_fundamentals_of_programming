from collections import deque
from collections.abc import Iterable, Iterator
import tracemalloc
from collections.abc import Callable, Iterable, Iterator
from typing import TypeVar


def read_measurements(lines: Iterable[str]) -> Iterator[float]:
    """Преобразует непустые строки в вещественные числа."""
    for line in lines:
        text = line.strip()
        if text:
            yield float(text)


def filter_range(
    values: Iterable[float], minimum: float, maximum: float
) -> Iterator[float]:
    """Выдаёт значения из диапазона с включёнными границами."""
    for value in values:
        if minimum <= value <= maximum:
            yield value


def moving_average(
    values: Iterable[float], window_size: int
) -> Iterator[float]:
    """Выдаёт среднее для каждого полного окна."""
    if type(window_size) is not int or window_size <= 0:
        raise ValueError("Размер окна должен быть положительным целым числом.")

    window: deque[float] = deque()

    for value in values:
        window.append(value)
        if len(window) == window_size:
            average = sum(window) / window_size
            window.popleft()
            yield average



#практическое расширение
T = TypeVar("T")


def take(n: int, iterable: Iterable[T]) -> Iterator[T]:
    """Выдаёт не более n первых элементов."""
    if n < 0:
        raise ValueError("Количество элементов не может быть отрицательным.")

    iterator = iter(iterable)
    for _ in range(n):
        try:
            value = next(iterator)
        except StopIteration:
            return
        yield value


def drop(n: int, iterable: Iterable[T]) -> Iterator[T]:
    """Пропускает n первых элементов и выдаёт оставшиеся."""
    if n < 0:
        raise ValueError("Количество элементов не может быть отрицательным.")

    iterator = iter(iterable)
    for _ in range(n):
        try:
            next(iterator)
        except StopIteration:
            return

    yield from iterator


def batch(iterable: Iterable[T], size: int) -> Iterator[tuple[T, ...]]:
    """Выдаёт пакеты заданного размера, включая последний неполный."""
    if size <= 0:
        raise ValueError("Размер пакета должен быть положительным.")

    items: list[T] = []
    for item in iterable:
        items.append(item)
        if len(items) == size:
            yield tuple(items)
            items = []

    if items:
        yield tuple(items)


#сравнение памяти в практическом расширении
def lazy_total(lines: Iterable[str]) -> float:
    """Суммирует результаты ленивого конвейера измерений."""
    values = read_measurements(lines)
    values = filter_range(values, 0.0, 99.0)
    values = moving_average(values, 1)
    return sum(values)


def eager_total(lines: Iterable[str]) -> float:
    """Суммирует результаты конвейера со списком на каждом этапе."""
    values = list(read_measurements(lines))
    values = list(filter_range(values, 0.0, 99.0))
    values = list(moving_average(values, 1))
    return sum(values)


def measure_peak(
    pipeline: Callable[[Iterable[str]], float], lines: Iterable[str]
) -> tuple[float, int]:
    """Возвращает результат конвейера и пиковый расход памяти в байтах."""
    tracemalloc.start()
    try:
        total = pipeline(lines)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    return total, peak

if __name__ == "__main__":
    raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]

    measurements = read_measurements(raw_lines)
    filtered = filter_range(measurements, 9.0, 15.0)
    averages = moving_average(filtered, 2)

    selected = take(3, drop(1, averages))
    for packet in batch(selected, 2):
        print(packet)

    print("Чтение", next(read_measurements(["", "10.0"])))
    print("Фильтр", next(filter_range([100.0, 9.0], 9.0, 15.0)))
    print("Среднее", next(moving_average([10.0, 12.0, 14.0], 3)))

    try:
        next(moving_average([10.0], 0))
    except ValueError as error:
        print(error)

    measurements = read_measurements(raw_lines)
    filtered = filter_range(measurements, 9.0, 15.0)
    averages = moving_average(filtered, 3)

    print("Первое среднее", next(averages))
    print("Второе среднее", next(averages))
    print("Остаток", list(averages))
    print("Повторный обход", list(averages))

    new_measurements = read_measurements(raw_lines)
    new_filtered = filter_range(new_measurements, 9.0, 15.0)
    new_averages = moving_average(new_filtered, 3)
    print("Новый конвейер", list(new_averages))
    print("Исходный список", raw_lines)

    even_squares = [number**2 for number in range(1, 21) if number % 2 == 0]
    line_lengths = {len(line) for line in raw_lines if line}
    squares_by_number = {number: number**2 for number in range(1, 11)}
    square_sum = sum(number**2 for number in range(1_000_000))

    print("Квадраты чётных чисел", even_squares)
    print("Длины непустых строк", line_lengths)
    print("Словарь квадратов", squares_by_number)
    print("Сумма квадратов", square_sum)


    big_lines = [str(number % 100) for number in range(100_000)]

    lazy_sum, lazy_peak = measure_peak(lazy_total, big_lines)
    eager_sum, eager_peak = measure_peak(eager_total, big_lines)

    print("Ленивый вариант", lazy_sum, lazy_peak, "байт")
    print("Вариант со списками", eager_sum, eager_peak, "байт")