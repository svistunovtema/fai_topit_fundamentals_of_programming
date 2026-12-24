import sys, tracemalloc


def measure(c, materialize):
    tracemalloc.reset_peak()
    start = tracemalloc.get_traced_memory()[0]
    rows = c.report_rows()
    if materialize:
        rows = list(rows)
    for row in rows:
        pass
    return tracemalloc.get_traced_memory()[1] - start


def memory(c):
    current, peak = tracemalloc.get_traced_memory()
    lines = [f"Текущая память: {current} Б, пиковая: {peak} Б"]
    for name, items in [
        ("Студенты", c.students),
        ("Работы", c.labs),
        ("Попытки", c.submissions),
    ]:
        lines.append(f"{name}: {len(items)}, контейнер: {sys.getsizeof(items)} Б")
    lines.append(
        f"Пик сверх базы, список: {measure(c,True)} Б, генератор: {measure(c,False)} Б"
    )
    return "\n".join(lines)
