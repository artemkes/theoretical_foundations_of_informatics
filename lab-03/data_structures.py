#Класс, моделирующий узел 
class Node:
    def __init__(self, value): #Инициализируем узел
        self.value = value
        self.next = None  #Ссылка на следующий узел, по умолчанию None (конец структуры данных)
    def __repr__(self):  #Вывод узла
        next_indicator = " -> ..." if self.next else " -> None"
        return f"Node(value={self.value}){next_indicator}"

class LinkedList: #Поверх узлов - связный список для хранения истории выдачи кнгиг
   
    def __init__(self):
        self.head = None  #Голова списка (начало)
        self.tail = None  #Хвост списка (конец) - нужен для O(1) вставки через append

    def append(self, value):
        new_node = Node(value)
        
        if self.head is None: #Если список пуст, новый узел становится и головой, и хвостом
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node #Привязываем к хвосту и переобозначаем хвост
            self.tail = new_node

    def traverse_recursive(self, node=None, is_start=True): #Рекурсивный обход списка
        #Начинаем с головы 
        if node is None and is_start:
            node = self.head
            
        #Базовый случай: дошли до конца
        if node is None:
            return []
        
        #Рекурсивный случай: текущее значение + результат обхода остатка
        #Передаем is_start=False, чтобы при node=None не начинать заново
        return [node.value] + self.traverse_recursive(node.next, is_start=False)

    def find_recursive(self, isbn, node=None, is_start=True): #Поиск - тоже рекурсивный, время - O(n)
        #Начинаем с головы 
        if node is None and is_start:
            node = self.head
            
        #Базовый случай 1 (провал): список закончился, ничего не нашли
        if node is None:
            return None
            
        #Базовый случай 2: найден ISBN
        if node.value.get('isbn') == isbn:
            return node.value
            
        #Рекурсивный случай: ищем дальше
        return self.find_recursive(isbn, node.next, is_start=False)
    
    def reverse(self): #Разворот связного списка
        prev = None
        current = self.head
        self.tail = self.head #С ног на голову
        while current is not None:
            next_node = current.next #ВАЖНО: сохраняем ссылку на следующий узел, иначе мы потеряем остаток списка, когда перезапишем current.next
            current.next = prev
            prev = current #Двигаем указатели вперед
            current = next_node
        self.head = prev #Новая голова - это последний узел, до которого мы дошли (prev)

    def __repr__(self): #Вывод списка
        values = self.traverse_recursive()
        return f"LinkedList({values})"

class Stack: #Стек возвратов поверх узлов
   
    def __init__(self): #Инициализация пустого стека
        self.head = None  #Вершина стека

    def push(self, isbn): #Добавление нового элемента на вершину O(1)
        new_node = Node(isbn)
        new_node.next = self.head
        self.head = new_node

    def pop(self): #Снятие элемента с вершины O(1)
        if self.head is None:
            raise IndexError("Попытка снять элемент с пустого стека возвратов")
        popped_value = self.head.value
        self.head = self.head.next
        return popped_value

    def remove_value(self, isbn): #Удаление из середины стека - O(n)
        current = self.head
        previous = None
        while current is not None:
            if current.value == isbn:
                if previous is None: 
                    self.head = current.next
                else:
                    previous.next = current.next #Попался! Следующий для предыдущего - следующий для удаляемого, дальше поработает сборщик мусора
                return True
            previous = current
            current = current.next
        return False  #Элемент не найден

    def __repr__(self): #Строковое представление стека
        elements = []
        current = self.head
        while current:
            elements.append(str(current.value))
            current = current.next
        return " -> ".join(elements) if elements else "Empty Stack"

class Queue:    
    def __init__(self): #Инициализируем пустую очередь
        self.head = None
        self.tail = None  

    def enqueue(self, value): #Добавление в хвост (O(1))
        new_node = Node(value)
        
        if self.tail is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node

    def dequeue(self): #Извлечение из головы (O(1))
        if self.head is None:
            raise IndexError("Извлечение из пустой очереди невозможно")
            
        value = self.head.value
        self.head = self.head.next  
        
        if self.head is None:         
            self.tail = None
            
        return value

    def __repr__(self): #Строковое представление
        nodes = []
        current = self.head
        while current:
            nodes.append(str(current.value))
            current = current.next
        return f"Queue([{', '.join(nodes)}])"

class HashTable: #Хэш-таблица поверх словаря для хранения записей о выдачах
  
    def __init__(self): #Инициализация
        self._data = {}

    def add(self, isbn: str, record: dict) -> None: #Добавление записи по ISBN
        if not isinstance(isbn, str):
            raise TypeError("Ключ хэш-таблицы (ISBN) должен быть неизменяемым типом (строкой).")
        self._data[isbn] = record

    def get(self, isbn: str) -> dict | None: #Возвращение записи по ISBN
        return self._data.get(isbn, None)

    def get_all_sections(self) -> set: #Множество уникальных разделов
        sections = set()
        for record in self._data.values():  #Предполагается, что в словаре record есть ключ 'раздел'
            if 'раздел' in record:
                sections.add(record['раздел'])
        return sections

    def __repr__(self) -> str: #Cтроковое представление
        return f"HashTable(записей: {len(self._data)})"