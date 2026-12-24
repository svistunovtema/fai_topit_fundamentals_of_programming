# CourseTracker 1.0

Консольный журнал одного курса. В нём можно регистрировать студентов, проверять попытки и отслеживать прогресс.

## Запуск на macOS и Linux

Нужен Python 3.10 или новее. Для самого приложения достаточно стандартной библиотеки. Для тестов нужен pytest. Откройте терминал в папке с README.md.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m course_tracker
```

После выхода запустите тесты командой `python -m pytest -q`.

## Команды

В квадратных скобках указаны необязательные аргументы. Сами скобки вводить не нужно. Варианты разделены знаком |. Названия из нескольких слов заключайте в кавычки.

```text
help
student add s001 "Анна Смирнова" P3120
student list [name|group|id]
student show s001
student deactivate s001
student activate s001
student search смир
lab add lab_01 "Базовые типы" 100 2026-10-15 python,types ["Описание"]
lab list
lab show lab_01
lab search python
submit s001 lab_01 87.5 "Первая попытка"
submission accept s001 lab_01 1
submission reject s001 lab_01 1 "Не пройдены проверки"
history s001
report student s001
report group
report lab lab_01
report missing
top 5
import students data/students.csv
import submissions data/submissions.csv
export json exports/report.json
export csv exports/report.csv
save
snapshot create
snapshot restore
undo
memory
memory profile
exit
```

Для проверки на готовых данных импортируйте студентов, создайте lab_01 командой из списка и импортируйте попытки. В примере одна строка содержит завышенный балл. Для ручного сценария начните с пустого курса и добавьте студента без импорта.

## Правила расчёта

Среднее и максимум считаются в баллах по всем попыткам, включая отклонённые. Диапазоны показывают долю от максимума соответствующей работы. Работа сдана, если хотя бы одна попытка принята. Рейтинг складывает лучшие принятые баллы за каждую работу. При равенстве на границе top выводятся все участники с таким результатом. Общий отчёт включает все группы и неактивных студентов. Деактивация запрещает новые попытки. Дедлайн хранится для справки.

## Файлы

Пути отсчитываются от каталога запуска. Команды save и exit записывают data/course.json. Экспорт JSON создаёт такую же структуру. В корне три массива объектов.

- students — student_id, full_name, group, registered, active.
- labs — laboratory_id, title, max_score, deadline, tags, description.
- submissions — student_id, laboratory_id, attempt, score, comment, status, created.

Даты и время записаны строками ISO 8601, теги массивом строк, active логическим значением, баллы и номера числами. Статусы — submitted, accepted, rejected.

CSV использует UTF-8, запятую и заголовок. Одна строка соответствует одной записи. Для студентов нужны student_id,full_name,group. Для попыток нужны student_id,laboratory_id,score. Можно добавить comment,status,created,attempt. Номера должны идти с единицы по порядку для каждой пары. Экспорт CSV содержит все поля попыток. Перед импортом создайте работы и зарегистрируйте студентов.

## Устройство и ограничения

__main__.py запускает cli.py. Консоль разбирает ввод и записывает события в course.log. models.py задаёт структуры данных, services.py управляет курсом и снимками, exceptions.py содержит ошибки. storage.py читает и сохраняет файлы, memory.py измеряет память. Обе команды памяти проводят одинаковое сравнение и сбрасывают пик tracemalloc перед каждым замером.

Приложение рассчитано на один процесс. Снимок и один шаг отмены доступны до выхода. Отмена меняет данные в памяти, уже экспортированные файлы остаются на диске. Полное копирование курса и последовательный поиск попыток замедляют работу на больших объёмах.
