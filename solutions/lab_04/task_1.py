values = [10, 20, 30]
iterator = iter(values)

print(iterator is values)
print(iter(iterator) is iterator)
print(next(iterator))
print(next(iterator))
print(next(iterator))
#print(next(iterator))

def consume(iterable) -> list:
    """Собирает элементы iterable, вручную используя iter() и next()."""
    result = []
    iterator = iter(iterable)

    while True:
        try:
            item = next(iterator)
        except StopIteration:
            return result
        result.append(item)


def my_enumerate(iterable, start=0):
    """Выдаёт пары из номера и элемента."""
    index = start
    for item in iterable:
        yield index, item
        index += 1

def my_zip(first, second):
    """Выдаёт пары до исчерпания одного из источников."""
    first_iterator = iter(first)
    second_iterator = iter(second)

    while True:
        try:
            left = next(first_iterator)
            right = next(second_iterator)
        except StopIteration:
            return

        yield left, right






if __name__ == "__main__":
    numbers = [10, 20, 30]

    print("Список", consume(numbers))
    print("Кортеж", consume((10, 20, 30)))
    print("Строка", consume("abc"))
    print("range", consume(range(3)))

    iterator = iter(numbers)
    print("Взяли заранее", next(iterator))  
    print("Остаток", consume(iterator))     

    print("Первый обход списка", consume(numbers))  
    print("Второй обход списка", consume(numbers))   

    iterator = iter(numbers)
    print("Первый обход итератора", consume(iterator))  
    print("Второй обход итератора", consume(iterator))   












    print("Список:", list(my_enumerate([10, 20], start=5)))
    print("Строка:", list(my_enumerate("ab")))

    squares = (n ** 2 for n in range(3))
    print("Генератор:", list(my_enumerate(squares)))

    print("Списки:", list(my_zip([1, 2, 3], [10, 20])))
    print("Строки:", list(my_zip("ab", "XYZ")))

    squares = (n ** 2 for n in range(3))
    letters = (letter for letter in "ab")
    print("Генераторы:", list(my_zip(squares, letters)))

    from task_2 import StepRange

    print("my_enumerate со StepRange:", list(my_enumerate(StepRange(0, 6, 2))))

    steps = StepRange(0, 6, 2)
    offsets = StepRange(10, 14, 2)
    print("my_zip со StepRange:", list(my_zip(steps, offsets)))