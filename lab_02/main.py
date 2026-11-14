# Читаем файл инпута

#Читаем файл, строки как списки
def read_raw(path):
    try:
        with open(path, encoding="utf-8") as f:
            return [line.rstrip("\n") for line in f if line.strip()]
    except FileNotFoundError:
        print(f"Файл {path} не найден.")
        return []

#Строим список словарей - функция над функциями
def create_students(raw_lines):
    students = []
    errors = []
    seen_ids = set()
    for line_no, line in enumerate(raw_lines, start=1):
        fields = parse_line(line)
        if fields is None:                      
            continue
        record, err = validate_and_build(fields, seen_ids, line_no)
        if err is not None:
            errors.append(err)
        else:
            seen_ids.add(record["number"])
            students.append(record)
    return students, errors

#Парсинг строки в список
def parse_line(line):
    line = line.strip()
    if line == "":
        return None
    return [part.strip() for part in line.split(";")]

#Заполняем список словарей, мониторим и обрабатываем ошибки
def validate_and_build(fields, seen_ids, line_no):
    if len(fields) != 6:
        return None, f"Строка {line_no}: неверное количество полей."
    id_str, name, group, s1, s2, s3 = fields
    if name == "":
        return None, f"Строка {line_no}: пустое имя участника."
    if group == "":
        return None, f"Строка {line_no}: пустая группа."
    try:
        number = int(id_str)
    except ValueError:
        return None, f"Строка {line_no}: номер не является целым числом."
    if number <= 0:
        return None, f"Строка {line_no}: номер должен быть положительным."
    if number in seen_ids:
        return None, f"Строка {line_no}: повторяющийся номер участника {number}."
    scores = []
    for i, raw in enumerate((s1, s2, s3), start=1):
        try:
            value = int(raw)
        except ValueError:
            return None, f"Строка {line_no}: балл за задачу {i} не целое число."
        if not (0 <= value <= 100):
            return None, f"Строка {line_no}: балл должен быть от 0 до 100."
        scores.append(value)
    return {
        "number": number,
        "name":   name,
        "group":  group,
        "scores": scores,
    }, None
#Cумма баллов студента
def total_score(student):
    return sum(student["scores"])
#Средний балл студента
def average_score(student):
    return round(sum(student["scores"]) / len(student["scores"]), 2)
#Категория успеваемости
def category(total):
    if total >= 240:
        return "Отличный результат"
    elif total >= 180:
        return "Хороший результат"
    elif total >= 120:
        return "Удовлетворительный результат"
    else:
        return "Требуется подготовка"
#Зачет и незачет
def passed(student):
    if total_score(student) < 180:
        return False
    return all(score >= 50 for score in student["scores"])
#Список прошедших
def passed_selection(students):
    return [s for s in students if passed(s)]
#Сортировочная функция
def rank_by_rating(students):
    return sorted(students, key=lambda s: (-total_score(s), s["name"]))
#Фильтрационная функция (очищено от регистров и пробелов)
def filter_by_group(students, group_query):
    query = group_query.strip().casefold()
    return [s for s in students if s["group"].casefold() == query]
#Поиск по имени
def filter_by_name_part(students, query):
    q = query.strip().casefold()
    return [s for s in students if q in s["name"].casefold()]
#Множество групп
def unique_groups(students):
    groups = {s["group"] for s in students}   
    return sorted(groups)
#Статистика по группе (множество)
def group_statistics(students):
    result = {}
    for group in unique_groups(students):
        members = [s for s in students if s["group"] == group]
        totals  = [total_score(s) for s in members]
        best = max(totals)
        top_names = [s["name"] for s in members if total_score(s) == best]
        result[group] = {
            "count":     len(members),
            "avg":       round(sum(totals) / len(totals), 2),
            "max":       best,
            "top_names": top_names,
        }
    return result
#Статистика по задаче (список словарей)  
def task_statistics(students):
    result = []
    for i in range(3):
        column = [s["scores"][i] for s in students]
        result.append({
            "avg": round(sum(column) / len(column), 2),
            "min": min(column),
            "max": max(column),
        })
    return result
#Вывод студента
def print_student(s):
    total = total_score(s)
    avg = average_score(s)
    cat = category(total)
    print(
        f"#{s['number']:>4}  {s['name']:<20}  {s['group']:<8}  "
        f"баллы={s['scores']}  "
        f"итог={total:>3}  "
        f"средний={avg:>6}  "
        f"категория={cat}")
             
#Вывод студентОВ
def print_students(students):
    if not students:
        print("Список пуст.")
        return
    for s in students:
        print_student(s)

#Вывод отранжированного рейтинга
def print_rating(students):
    if not students:
        print("Нет участников для рейтинга.")
        return
    rating = rank_by_rating(students)             # сортируем
    print("№    Имя                    Группа    Итог")
    print("-" * 50)
    for i, s in enumerate(rating, start=1):     # нумерация с 1
        print(
            f"{i:<4} {s['name']:<22} {s['group']:<8} {total_score(s)}"
        )

#Вывод результатов поиска
def print_search_results(students, message_if_empty="Ничего не найдено."):
    if not students:
        print(message_if_empty)
        return
    print_students(students)

#Вывод сдавших
def print_passed(students):
    passed = passed_selection(students)
    if not passed:
        print("Никто не прошёл отбор.")
        return
    print(f"Прошли отбор: {len(passed)} участников")
    print("-" * 50)
    print_students(passed)

#Вывод по группам
def print_group_statistics(students):
    if not students:
        print("Нет данных для статистики.")
        return
    stats = group_statistics(students)
    for group in sorted(stats):              
        info = stats[group]
        print(f"\nГруппа {group}:")
        print(f"  Участников:      {info['count']}")
        print(f"  Средний итог:    {info['avg']}")
        print(f"  Максимум:        {info['max']}")
        print(f"  Лучшие:          {', '.join(info['top_names'])}")

#Вывод по задачам
def print_task_statistics(students):
    if not students:
        print("Нет данных для статистики.")
        return
    stats = task_statistics(students)
    print("Задача     Средний    Минимум    Максимум")
    print("-" * 42)
    for i, st in enumerate(stats, start=1):
        print(f"  {i}        {st['avg']:>6}     {st['min']:>5}      {st['max']:>5}")

#Вывод групп
def print_unique_groups(students):
    groups = unique_groups(students)
    if not groups:
        print("Групп не найдено.")
        return
    print("Уникальные группы:")
    for g in groups:
        print(f"  {g}")

#Надфункция вывода
def print_all_statistics(students):
    if not students:
        print("Нет данных для статистики.")
        return
    print("=" * 50)
    print_unique_groups(students)
    print()
    print("=" * 50)
    print_group_statistics(students)
    print()
    print("=" * 50)
    print_task_statistics(students)
    
#Склеиваем отчет
def build_report_text(students, errors):
    lines = []

    # --- шапка и сводка ---
    lines.append("=" * 60)
    lines.append("ОТЧЁТ ПО РЕЗУЛЬТАТАМ ТУРНИРА")
    lines.append("=" * 60)
    lines.append(f"Корректных записей:   {len(students)}")
    lines.append(f"Некорректных записей: {len(errors)}")
    lines.append("")

    # --- 3. уникальные группы ---
    lines.append("-" * 60)
    lines.append("УНИКАЛЬНЫЕ ГРУППЫ")
    lines.append("-" * 60)
    for g in unique_groups(students):
        lines.append(f"  {g}")
    lines.append("")

    # --- 4. общий рейтинг ---
    lines.append("-" * 60)
    lines.append("ОБЩИЙ РЕЙТИНГ")
    lines.append("-" * 60)
    for i, s in enumerate(rank_by_rating(students), start=1):
        lines.append(
            f"{i:>3}. {s['name']:<22} {s['group']:<8} "
            f"итог={total_score(s)}"
        )
    lines.append("")

    # --- 5. прошедшие отбор ---
    lines.append("-" * 60)
    lines.append("УЧАСТНИКИ, ПРОШЕДШИЕ ОТБОР")
    lines.append("-" * 60)
    passed = passed_selection(students)
    if passed:
        for s in passed:
            lines.append(
                f"  {s['name']:<22} {s['group']:<8} итог={total_score(s)}"
            )
    else:
        lines.append("  (никто не прошёл)")
    lines.append("")

    # --- 6. статистика по группам ---
    lines.append("-" * 60)
    lines.append("СТАТИСТИКА ПО ГРУППАМ")
    lines.append("-" * 60)
    if students:
        for group, info in sorted(group_statistics(students).items()):
            lines.append(f"  Группа {group}:")
            lines.append(f"    участников: {info['count']}")
            lines.append(f"    средний:    {info['avg']}")
            lines.append(f"    максимум:   {info['max']}")
            lines.append(f"    лучшие:     {', '.join(info['top_names'])}")
    else:
        lines.append("  (нет данных)")
    lines.append("")

    # --- 7. статистика по задачам ---
    lines.append("-" * 60)
    lines.append("СТАТИСТИКА ПО ЗАДАЧАМ")
    lines.append("-" * 60)
    if students:
        for i, st in enumerate(task_statistics(students), start=1):
            lines.append(
                f"  Задача {i}: средний={st['avg']}, "
                f"минимум={st['min']}, максимум={st['max']}"
            )
    else:
        lines.append("  (нет данных)")
    lines.append("")

    # --- 8. ошибки входных данных ---
    lines.append("-" * 60)
    lines.append("ОШИБКИ ВХОДНЫХ ДАННЫХ")
    lines.append("-" * 60)
    if errors:
        for e in errors:
            lines.append(f"  {e}")
    else:
        lines.append("  (ошибок нет)")

    return "\n".join(lines)
#Сохранение в файл
def save_report(filepath, text):
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(text)
        return True
    except OSError as e:
        print(f"Не удалось сохранить отчёт: {e}")
        return False
#Меню
def show_menu():
    print("""
=============================
   МЕНЮ
=============================
1. Показать всех участников
2. Показать общий рейтинг
3. Найти участников по группе
4. Найти участников по части имени
5. Показать участников, прошедших отбор
6. Показать статистику
7. Сохранить отчёт
0. Завершить программу
""")
def main():
    students, errors = create_students(read_raw("input.txt"))

    if not students:
        print("Корректных записей нет.")
        return
    if errors:
        print(f"Обнаружено некорректных записей:{len(errors)}")
        print("Подробности - см. отчет, сохраняется по кнопке 7")

    while True:
        show_menu()
        choice = input("Выберите пункт: ").strip()

        if choice == "1":
            print_students(students)
          

        elif choice == "2":
            print_rating(students)

        elif choice == "3":
            query = input("Введите группу: ")
            result = filter_by_group(students, query)
            print_search_results(result, "Участников этой группы нет.")

        elif choice == "4":
            query = input("Введите часть имени: ")
            result = filter_by_name_part(students, query)
            print_search_results(result)

        elif choice == "5":
            print_passed(students)

        elif choice == "6":
            print_all_statistics(students)

        elif choice == "7":
            text = build_report_text(students, errors)
            if save_report("tournament_report.txt", text):
                print("Отчёт сохранён: tournament_report.txt")

        elif choice == "0":
            print("До свидания.")
            break

        else:
            print("Неизвестный пункт меню.")
#Тесты
def run_tests():
    # ---------- фиктивные участники ----------
    a = {"number": 1, "name": "Иванов Иван",   "group": "ПИ-101",
         "scores": [80, 75, 90]}     # total = 245, avg = 81.67
    b = {"number": 2, "name": "Петрова Анна",  "group": "ПИ-102",
         "scores": [100, 95, 90]}    # total = 285, avg = 95.0
    c = {"number": 3, "name": "Сидоров Олег",  "group": "ПИ-101",
         "scores": [60, 45, 70]}     # total = 175, avg = 58.33
    d = {"number": 4, "name": "Антонов Пётр",  "group": "ПИ-101",
         "scores": [80, 75, 90]}     # total = 245, avg = 81.67
    sample = [a, b, c, d]

    # =========================================================
    # 1. ВЫЧИСЛЕНИЕ ИТОГОВОГО БАЛЛА
    # =========================================================
    assert total_score(a) == 245, "total_score: 80+75+90 != 245"
    assert total_score(b) == 285, "total_score: 100+95+90 != 285"
    assert total_score(c) == 175, "total_score: 60+45+70 != 175"
    assert total_score({"scores": [0, 0, 0]}) == 0,   "total_score: нули"
    assert total_score({"scores": [100, 100, 100]}) == 300, "total_score: максимум"

    # =========================================================
    # 2. ВЫЧИСЛЕНИЕ СРЕДНЕГО БАЛЛА (округление до 2 знаков)
    # =========================================================
    assert average_score(a) == 81.67, "average_score: 245/3 должно быть 81.67"
    assert average_score(b) == 95.0,  "average_score: 285/3 должно быть 95.0"
    assert average_score(c) == 58.33, "average_score: 175/3 должно быть 58.33"
    assert average_score({"scores": [0, 0, 0]}) == 0.0, "average_score: нули"

    # =========================================================
    # 3. ОПРЕДЕЛЕНИЕ КАТЕГОРИИ (обычные случаи)
    # =========================================================
    assert category(300) == "Отличный результат",             "category: 300"
    assert category(245) == "Отличный результат",             "category: 245"
    assert category(200) == "Хороший результат",              "category: 200"
    assert category(150) == "Удовлетворительный результат",   "category: 150"
    assert category(50)  == "Требуется подготовка",           "category: 50"
    assert category(0)   == "Требуется подготовка",           "category: 0"

    # =========================================================
    # 4. ГРАНИЧНЫЕ ЗНАЧЕНИЯ КАТЕГОРИЙ — все шесть!
    # =========================================================
    assert category(119) == "Требуется подготовка",           "граница 119"
    assert category(120) == "Удовлетворительный результат",   "граница 120"
    assert category(179) == "Удовлетворительный результат",   "граница 179"
    assert category(180) == "Хороший результат",              "граница 180"
    assert category(239) == "Хороший результат",              "граница 239"
    assert category(240) == "Отличный результат",             "граница 240"

    # =========================================================
    # 5. ФИЛЬТРАЦИЯ ПО ГРУППЕ (регистр и пробелы игнорируются)
    # =========================================================
    assert len(filter_by_group(sample, "ПИ-101")) == 3, "фильтр: ПИ-101 = 3"
    assert len(filter_by_group(sample, "ПИ-102")) == 1, "фильтр: ПИ-102 = 1"
    assert len(filter_by_group(sample, "ПИ-999")) == 0, "фильтр: пусто"

    # регистр
    assert len(filter_by_group(sample, "пи-101")) == 3, "фильтр: нижний регистр"
    assert len(filter_by_group(sample, "Пи-101")) == 3, "фильтр: смешанный регистр"

    # пробелы в начале и в конце запроса
    assert len(filter_by_group(sample, "  ПИ-101  ")) == 3, "фильтр: пробелы"

    # проверим, что вернулись именно нужные записи
    ids = [s["number"] for s in filter_by_group(sample, "ПИ-101")]
    assert sorted(ids) == [1, 3, 4], "фильтр: номера участников ПИ-101"

    # =========================================================
    # 6. ПОИСК ПО ЧАСТИ ИМЕНИ (без учёта регистра)
    # =========================================================
    # точное имя с разным регистром
    r = filter_by_name_part(sample, "ИВАН")
    assert len(r) == 1 and r[0]["number"] == 1, "поиск: ИВАН -> Иванов Иван"

    r = filter_by_name_part(sample, "иван")
    assert len(r) == 1 and r[0]["number"] == 1, "поиск: иван (нижний)"

    # подстрока в середине имени
    r = filter_by_name_part(sample, "ва")
    ids = sorted(s["number"] for s in r)
    assert ids == [1, 2], "поиск: 'ва' -> Иванов и Петрова"

    # ничего не найдено
    assert filter_by_name_part(sample, "xyz") == [], "поиск: xyz -> пусто"

    # пробелы в запросе игнорируются
    assert len(filter_by_name_part(sample, "  ИВАН  ")) == 1, "поиск: пробелы"

    # =========================================================
    # 7. ПОРЯДОК УЧАСТНИКОВ В РЕЙТИНГЕ
    # =========================================================
    rating = rank_by_rating(sample)
    ids = [s["number"] for s in rating]
    # b: 285, d и a: 245 (по имени: Антонов < Иванов), c: 175
    assert ids == [2, 4, 1, 3], "рейтинг: неверный порядок"

    # при равных баллах — по имени по возрастанию
    assert rating[1]["name"] == "Антонов Пётр", "рейтинг: Антонов раньше Иванова"
    assert rating[2]["name"] == "Иванов Иван",  "рейтинг: Иванов после Антонова"

    # сортировка НЕ должна менять исходный список
    assert [s["number"] for s in sample] == [1, 2, 3, 4], \
        "рейтинг: исходный список изменился"
    assert rating is not sample, "рейтинг: должен быть новый список"

    # =========================================================
    # 8. УСЛОВИЕ ПРОХОЖДЕНИЯ ОТБОРА
    # =========================================================
    # предикат на одном участнике
    assert passed(b) is True,  "отбор: b (285, все >= 50) — прошёл"
    assert passed(a) is True,  "отбор: a (245, все >= 50) — прошёл"
    assert passed(c) is False, "отбор: c (175 < 180) — не прошёл"
    assert passed({"scores": [100, 100, 0]}) is False, \
        "отбор: итог 200, но есть балл 0 < 50 — не прошёл"
    assert passed({"scores": [60, 55, 55]}) is False, \
        "отбор: итог 170 < 180 — не прошёл"

    # фильтр по списку
    passed_ids = sorted(s["number"] for s in passed_selection(sample))
    assert passed_ids == [1, 2, 4], "отбор: должны пройти 1, 2, 4"

    # =========================================================
    # 9. УНИКАЛЬНЫЕ ГРУППЫ (множество)
    # =========================================================
    assert unique_groups(sample) == ["ПИ-101", "ПИ-102"], \
        "unique_groups: алфавитный порядок"
    assert unique_groups([]) == [], "unique_groups: пустой список"

    # =========================================================
    # 10. СТАТИСТИКА ПО ЗАДАЧАМ
    # =========================================================
    ts = task_statistics(sample)
    assert len(ts) == 3, "task_statistics: должно быть три задачи"

    # задача 1: баллы 80, 100, 60, 80 -> avg 80.0, min 60, max 100
    assert ts[0]["min"] == 60,   "task_statistics: задача 1 min"
    assert ts[0]["max"] == 100,  "task_statistics: задача 1 max"
    assert ts[0]["avg"] == 80.0, "task_statistics: задача 1 avg"

    # задача 2: баллы 75, 95, 45, 75 -> avg 72.5, min 45, max 95
    assert ts[1]["min"] == 45,   "task_statistics: задача 2 min"
    assert ts[1]["max"] == 95,   "task_statistics: задача 2 max"
    assert ts[1]["avg"] == 72.5, "task_statistics: задача 2 avg"

    # задача 3: баллы 90, 90, 70, 90 -> avg 85.0, min 70, max 90
    assert ts[2]["min"] == 70,   "task_statistics: задача 3 min"
    assert ts[2]["max"] == 90,   "task_statistics: задача 3 max"
    assert ts[2]["avg"] == 85.0, "task_statistics: задача 3 avg"

    # =========================================================
    # 11. СТАТИСТИКА ПО ГРУППАМ
    # =========================================================
    gs = group_statistics(sample)

    # ПИ-101: участники a, c, d
    assert gs["ПИ-101"]["count"] == 3,            "group_statistics: ПИ-101 count"
    assert gs["ПИ-101"]["max"] == 245,            "group_statistics: ПИ-101 max"
    # a: 245, c: 175, d: 245 -> avg = 665 / 3 = 221.67
    assert gs["ПИ-101"]["avg"] == 221.67,         "group_statistics: ПИ-101 avg"
    # у a и d одинаковый максимум — должны попасть оба
    assert set(gs["ПИ-101"]["top_names"]) == {"Иванов Иван", "Антонов Пётр"}, \
        "group_statistics: ПИ-101 лучшие"

    # ПИ-102: только b
    assert gs["ПИ-102"]["count"] == 1,            "group_statistics: ПИ-102 count"
    assert gs["ПИ-102"]["max"] == 285,            "group_statistics: ПИ-102 max"
    assert gs["ПИ-102"]["top_names"] == ["Петрова Анна"], \
        "group_statistics: ПИ-102 лучший"

    # пустой список — не падать
    assert group_statistics([]) == {}, "group_statistics: пусто -> {}"

    # =========================================================
    # 12. ОТЧЁТ (текст собирается, а не пишется в файл)
    # =========================================================
    report = build_report_text(sample, ["Строка 5: тестовая ошибка."])
    assert "Корректных записей:   4"      in report, "отчёт: счётчик корректных"
    assert "Некорректных записей: 1"      in report, "отчёт: счётчик ошибочных"
    assert "УНИКАЛЬНЫЕ ГРУППЫ"            in report, "отчёт: раздел групп"
    assert "ОБЩИЙ РЕЙТИНГ"                in report, "отчёт: раздел рейтинга"
    assert "ПРОШЕДШИЕ ОТБОР"              in report, "отчёт: раздел отбора"
    assert "СТАТИСТИКА ПО ГРУППАМ"        in report, "отчёт: раздел групп"
    assert "СТАТИСТИКА ПО ЗАДАЧАМ"        in report, "отчёт: раздел задач"
    assert "ОШИБКИ ВХОДНЫХ ДАННЫХ"        in report, "отчёт: раздел ошибок"
    assert "Петрова Анна"                 in report, "отчёт: содержит участника"
    assert "Строка 5"                     in report, "отчёт: содержит ошибку"

    # пустой отчёт не должен падать
    empty = build_report_text([], [])
    assert "Корректных записей:   0" in empty, "отчёт: пустой — счётчик"
    assert "(нет данных)"             in empty, "отчёт: пустой — заглушка"

    # =========================================================
    # ЕСЛИ ДОШЛИ ДО СЮДА — ВСЁ ПРОШЛО
    # =========================================================
    print("Все проверки пройдены.")


if __name__ == "__main__":
    run_tests()
    try:
        main()
    except KeyboardInterrupt:
        print("\nПрервано пользователем. Нажмите 0, чтобы выйти и запустить заново.")