import os #Иначе ищет не там - см. ниже
from data_structures import Node, LinkedList, Stack, Queue, HashTable
def validate_record(fields: list[str], line_num: int, seen_nums: set, seen_isbns: set) -> tuple[dict | None, str | None]: #Проверяем строку на корректность
    #Строка содержит ровно пять полей
    if len(fields) != 5:
        return None, f"Строка {line_num}: неверное количество полей."
    num_str, reader, isbn, section, title = [f.strip() for f in fields]
    #Номер выдачи — положительное целое число
    try:
        issue_num = int(num_str)
        if issue_num <= 0:
            raise ValueError
    except ValueError:
        return None, f"Строка {line_num}: неверный формат номера выдачи."
    #Номера выдач не повторяются
    if issue_num in seen_nums:
        return None, f"Строка {line_num}: повторяющийся номер выдачи {issue_num}."  
    #Поля не являются пустыми строками
    if not reader:
        return None, f"Строка {line_num}: пустое обязательное поле: 'читатель'."
    if not isbn:
        return None, f"Строка {line_num}: пустое обязательное поле: 'isbn'."
    if not section:
        return None, f"Строка {line_num}: пустое обязательное поле: 'раздел'."
    if not title:
        return None, f"Строка {line_num}: пустое обязательное поле: 'название'."
    #ISBN не повторяется
    if isbn in seen_isbns:
        return None, f"Строка {line_num}: повторяющийся ISBN {isbn}."
    #Если все проверки пройдены, возвращаем запись
    record = {
        'номер': issue_num,
        'читатель': reader,
        'isbn': isbn,
        'раздел': section,
        'название': title
    }
    return record, None
def load_and_parse_file(filename: str) -> tuple[Queue, HashTable, list[str], int]: #Загружает выдачи из файла, проверяет их, наполняет структуры данных. Возвращает: (очередь выдач, хэш-таблица по ISBN, список ошибок, кол-во корректных записей).
    issues_queue = Queue()
    hash_table = HashTable()
    errors = []
    valid_records = []
    seen_nums = set()   #Для проверки уникальности номеров
    seen_isbns = set()  #Для проверки уникальности ISBN
    try:
        with open(filename, 'r', encoding='utf-8') as file:
            lines = file.readlines()
    # --- ОТЛАДКА ---
        print(f"[DEBUG] Прочитано строк: {len(lines)}")
        if lines:
            print(f"[DEBUG] Первая строка (repr): {repr(lines[0][:200])}")
        # ---------------
    except FileNotFoundError:
        errors.append(f"Ошибка: Входной файл '{filename}' не найден.")
        print(f"[DEBUG] Файл НЕ НАЙДЕН по пути: {filename}")
        print(f"[DEBUG] Текущая рабочая директория: {__import__('os').getcwd()}")
        return issues_queue, hash_table, errors, 0
    for i, line in enumerate(lines, start=1):
        line = line.strip()
        if not line:  #Пустые строки пропускаем без регистрации ошибки
            continue
        fields = line.split(';')
        record, error_msg = validate_record(fields, i, seen_nums, seen_isbns)
        if error_msg:
            errors.append(error_msg)
        else:
            #Запоминаем номер и ISBN как встреченные
            seen_nums.add(record['номер'])
            seen_isbns.add(record['isbn'])
            #Добавляем в хэш-таблицу
            hash_table.add(record['isbn'], record)
            #Сохраняем для последующей сортировки
            valid_records.append(record)
    #Сортируем записи по номеру выдачи (по возрастанию)
    valid_records.sort(key=lambda r: r['номер'])
    #Распределяем отсортированные записи в очередь выдач
    for record in valid_records:
        issues_queue.enqueue(record)
        
    return issues_queue, hash_table, errors, len(valid_records)

def issue_book(queue: Queue, history: LinkedList, return_stack: Stack, hash_table: HashTable) -> dict | None: # Выдает книгу из очереди читателю. Возвращает выданную запись (словарь) или None, если очередь пуста.
    try:
        #Пытаемся извлечь из головы очереди (FIFO)
        record = queue.dequeue()
    except IndexError:
        #Обработка ситуации "Выдача при пустой очереди" 
        print("Ошибка: Очередь выдач пуста. Нет книг для выдачи.")
        return None
    #Добавляем в конец связного списка истории
    history.append(record)
    #Кладем ISBN на вершину стека возвратов
    return_stack.push(record['isbn'])
    print(f"Книга '{record['название']}' выдана клиенту {record['читатель']}.")
    return record

def return_book(return_stack: Stack, isbn: str) -> bool: #Возвращает книгу по ISBN, удаляя её из стека возвратов. Возвращает True, если ISBN найден и удален, иначе False.
    is_removed = return_stack.remove_value(isbn)
    if is_removed:
        print(f"Книга с ISBN {isbn} успешно возвращена.")
    else:
        #Обработка ситуации "Возврат книги, которая не выдавалась" 
        print(f"Ошибка: Книга с ISBN {isbn} не найдена среди выданных (или уже возвращена).")
    return is_removed

def cancel_last_issue(return_stack: Stack) -> str | None: #Отменяет последнюю выдачу, снимая ISBN с вершины стека возвратов. Возвращает ISBN или None, если стек пуст.
    try:
        isbn = return_stack.pop()
        print(f"Последняя выдача для ISBN {isbn} отменена.")
        return isbn
    except IndexError:
        #Обработка ошибки: снятие ISBN с пустого стека возвратов 
        print("Ошибка: Нет активных выдач для отмены (стек возвратов пуст).")
        return None

def show_statistics(hash_table: HashTable, return_stack: Stack) -> dict:   #Считает статистику по разделам библиотеки. Возвращает словарь: {раздел: {'total': кол-во выдач, 'unreturned': не возвращено, 'latest': макс. номер выдачи}}
    if not hash_table._data:
        #Обработка ошибки: невозможность вычислить статистику для пустого набора 
        print("Статистика не определена: корректныые записи отсутствуют.")
        return {}
    #Собираем все невозвращенные ISBN из стека в обычное множество для быстрого поиска O(1)
    unreturned_isbns = set()
    current = return_stack.head
    while current:
        unreturned_isbns.add(current.value)
        current = current.next
    stats = {}
    #Проходим по всем записям в хэш-таблице
    for record in hash_table._data.values():
        section = record['раздел']
        issue_num = record['номер']
        isbn = record['isbn']
        #Если раздела еще нет в статистике — инициализируем
        if section not in stats:
            stats[section] = {
                'total': 0, 
                'unreturned': 0, 
                'latest': issue_num
            }
        #Считаем количество выдач
        stats[section]['total'] += 1
        #Считаем невозвращенные книги
        if isbn in unreturned_isbns:
            stats[section]['unreturned'] += 1
        #Ищем максимальный номер выдачи (самую позднюю)
        if issue_num > stats[section]['latest']:
            stats[section]['latest'] = issue_num
        # Выводим красивую таблицу в консоль
        print("\n--- Статистика по разделам ---")
        print(
        f" {'Раздел':<20} | {'Выдач':<6} | {'Не возвращено':<14} | {'Макс. номер':<10}"
        )
        print("-" * 60)

        for section, data in sorted(stats.items()):
         print(
      f" {section:<20} | {data['total']:<6} | {data['unreturned']:<14} |"
      f" {data['latest']:<10}"
  )
    print("-" * 60)
    return stats


def save_report(filename: str, valid_count: int, errors: list[str], unique_sections: set[str], stats: dict, history_list: list[dict]) -> None:  #Сохраняет отчет в файл issues_report.txt, содержащий 6 пунктов из задания.
    try:
        with open(filename, 'w', encoding='utf-8') as file:
            file.write("=== ОТЧЕТ ПО БИБЛИОТЕКЕ ===\n\n")
            #1. Количество корректных записей
            file.write(f"1. Количество корректных записей: {valid_count}\n\n")
            #2. Количество некорректных записей
            file.write(f"2. Количество некорректных записей: {len(errors)}\n\n")
            #3. Перечень уникальных разделов (в алфавитном порядке)
            file.write("3. Уникальные разделы:\n")
            for sec in sorted(unique_sections):
                file.write(f"   - {sec}\n")
            file.write("\n")
            #4. Статистика по разделам
            file.write("4. Статистика по разделам:\n")
            if not stats:
                file.write("   Нет данных.\n")
            for sec, data in sorted(stats.items()):
                file.write(f"   [{sec}] Выдач: {data['total']}, Не возвращено: {data['unreturned']}, Макс. номер: {data['latest']}\n")
            file.write("\n")
            #5. Список выданных книг (история)
            file.write("5. Список выданных книг:\n")
            if not history_list:
                file.write("   История пуста.\n")
            for rec in history_list:
                file.write(f"   №{rec['номер']}: {rec['название']} (ISBN: {rec['isbn']}, Читатель: {rec['читатель']})\n")
            file.write("\n")
            #6. Список ошибок входных данных
            file.write("6. Ошибки входных данных:\n")
            if not errors:
                file.write("   Ошибок не обнаружено.\n")
            for error in errors:
                file.write(f"   - {error}\n")
        print(f"Отчет успешно сохранен в файл: {filename}")
    except OSError as e:
        print(f"Ошибка при сохранении отчета: {e}")

def run_tests() -> None: #Автоматические проверки 
    print("--- Запуск автоматических проверок ---")
    #1. Очередь: FIFO (первый пришел - первый ушел)
    q = Queue()
    q.enqueue("A")
    q.enqueue("B")
    assert q.dequeue() == "A", "Очередь: нарушен принцип FIFO"
    #2. Очередь: извлечение из пустой очереди выбрасывает IndexError
    try:
        q.dequeue() # Извлекли B
        q.dequeue() # Очередь пуста - должно быть исключение
        assert False, "Очередь: не выбросила IndexError при извлечении из пустой"
    except IndexError:
        is_index_error_raised = True #Ошибка ожидаема и перехвачена
    assert is_index_error_raised, "Очередь: не выбросила IndexError при извлечении из пустой"
    #3. Стек: LIFO (последний пришел - первый ушел)
    s = Stack()
    s.push("A")
    s.push("B")
    assert s.pop() == "B", "Стек: нарушен принцип LIFO"
    #4. Стек: снятие с пустого стека выбрасывает IndexError
    s.pop() # Извлекли A, стек пуст
    is_index_error_raised = False
    try:
        s.pop() 
    except IndexError:
        is_index_error_raised = True
    assert is_index_error_raised, "Стек: не выбросил IndexError при снятии с пустого"
    #5. Стек: удаление из середины (самое важное!)
    s.push("X")
    s.push("Y")
    s.push("Z")
    assert s.remove_value("Y") is True, "Стек: не удалось удалить из середины"
    assert s.pop() == "Z" and s.pop() == "X", "Стек: нарушен порядок после удаления из середины"
    #6. Стек: удаление отсутствующего элемента возвращает False
    assert s.remove_value("NotFound") is False, "Стек: удаление отсутствующего элемента не вернуло False"
    #7. Связный список: добавление и разворот
    ll = LinkedList()
    ll.append(1)
    ll.append(2)
    ll.append(3)
    ll.reverse()
    assert ll.traverse_recursive() == [3, 2, 1], "Связный список: разворот выполнен неверно"
   #8. Рекурсивный поиск
    ll_isbn = LinkedList()
    ll_isbn.append({'isbn': 'AAA', 'название': 'Книга 1'})
    ll_isbn.append({'isbn': 'BBB', 'название': 'Книга 2'})
    assert ll_isbn.find_recursive('BBB')['название'] == 'Книга 2', "Поиск не нашёл существующий ISBN"
    assert ll_isbn.find_recursive('ZZZ') is None, "Поиск вернул не- None для отсутствующего ISBN"
    #9. Хэш-таблица: добавление и поиск
    ht = HashTable()
    test_rec = {'isbn': '123', 'раздел': 'IT', 'номер': 1}
    ht.add('123', test_rec)
    assert ht.get('123') == test_rec, "Хэш-таблица: не удалось получить запись"
    assert ht.get('999') is None, "Хэш-таблица: вернула данные для несуществующего ключа"
    #10. Хэш-таблица: неизменяемость ключа
    try:
        ht.add(['123'], test_rec) # Список нельзя делать ключом
        assert False, "Хэш-таблица: не выбросила TypeError для изменяемого ключа"
    except TypeError:
        is_type_error_raised = True
    assert is_type_error_raised, "Хэш-таблица: не выбросила TypeError для изменяемого ключа"
    #11. Валидация: проверка некорректного количества полей
    rec, err = validate_record(["1", "Иванов"], 1, set(), set())
    assert rec is None and "неверное количество полей" in err, "Валидация: не поймала неверное число полей"
    print("--- Все автоматические проверки пройдены успешно! ---\n")

def print_menu(): #Вывод консольного меню
     print("\n=== КАТАЛОГ БИБЛИОТЕКИ ===")
     print("1. Показать очередь выдач")
     print("2. Выдать книгу")
     print("3. Вернуть книгу по ISBN")
     print("4. Отменить последнюю выдачу")
     print("5. Показать историю выдач")
     print("6. Развернуть историю")
     print("7. Показать статистику")
     print("8. Найти книгу по ISBN")
     print("9. Сохранить отчёт")
     print("0. Завершить программу")
     print("==========================")

def main(): #Главная надфункция
    #1. Запускаем автоматические проверки
    run_tests()
    #2. Инициализируем структуры данных
    history = LinkedList()     
    return_stack = Stack()      
    filename = os.path.join(os.path.dirname(os.path.abspath(__file__)), "issues.txt")
    #3. Загружаем данные из файла
    print(f"Загрузка данных из файла '{filename}'...")
    queue, hash_table, errors, valid_count = load_and_parse_file(filename)
    if errors:
        print(f"Внимание: обнаружено {len(errors)} ошибок при чтении файла. Подробности можно увидеть в отчете (п. 9).")
    print(f"Успешно загружено корректных записей: {valid_count}")
    #4. Главный цикл программы (меню)
    while True:
        print_menu()
        choice = input("Выберите пункт меню: ").strip()
        if choice == "1":
            print("\nОчередь выдач:")
            print(queue)
        elif choice == "2":
            issue_book(queue, history, return_stack, hash_table)
        elif choice == "3":
            isbn = input("Введите ISBN книги для возврата: ").strip()
            return_book(return_stack, isbn)
        elif choice == "4":
            cancel_last_issue(return_stack)
        elif choice == "5":
            print("\nИстория выдач (рекурсивный обход):")
            hist = history.traverse_recursive()
            if not hist:
                print("  История пуста.")
            else:
                for rec in hist:
                    print(f"  №{rec['номер']} | {rec['название']} | ISBN: {rec['isbn']} | Читатель: {rec['читатель']}")
        elif choice == "6":
            history.reverse()
            print("История выдач успешно развернута (изменен порядок ссылок в связном списке).")
        elif choice == "7":
            show_statistics(hash_table, return_stack)
        elif choice == "8":
            isbn = input("Введите ISBN для поиска: ").strip()
            record = hash_table.get(isbn)
            if record:
                print(f"Найдено: №{record['номер']} | {record['название']} | Раздел: {record['раздел']} | Читатель: {record['читатель']}")
            else:
                # Обработка ошибки: Отсутствие результатов поиска
                print(f"Книга с ISBN {isbn} не найдена в базе.")
        elif choice == "9":
            print("\nСбор данных для отчета...")
            unique_sections = hash_table.get_all_sections()
            history_list = history.traverse_recursive()
            stats = show_statistics(hash_table, return_stack)
            save_report("issues_report.txt", valid_count, errors, unique_sections, stats, history_list)
        elif choice == "0":
            # 0. Завершить программу
            print("Выход из программы. До свидания!")
            break
        else:
            # Обработка ошибки: Неизвестный пункт меню
            print("Ошибка: Неизвестный пункт меню. Пожалуйста, введите число от 0 до 9.")

if __name__ == '__main__':
    main()