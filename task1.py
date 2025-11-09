import random
import time

# Реалізація LRU-кешу

class Node:
    def __init__(self, key, value):
        self.data = (key, value)
        self.next = None
        self.prev = None

class DoublyLinkedList:
    def __init__(self):
        self.head = None # найновіший елемент
        self.tail = None # найстаріший елемент

    def push(self, key, value):

        new_node = Node(key, value)
        new_node.next = self.head
        if self.head:
            self.head.prev = new_node
        else:
            self.tail = new_node
        self.head = new_node
        return new_node

    def remove(self, node):
        if node.prev:
            node.prev.next = node.next
        else:
            self.head = node.next

        if node.next:
            node.next.prev = node.prev
        else:
            self.tail = node.prev
        
        # Повністю ізолюємо вузол
        node.prev = None
        node.next = None

    def move_to_front(self, node):

        # Переміщує існуючий вузол на початок списку
        if node != self.head:
            self.remove(node)
            node.next = self.head
            node.prev = None
            if self.head:
                self.head.prev = node
            self.head = node
            if not self.tail:
                self.tail = node

    def remove_last(self):

        # Видаляє останній елемент зі списку і повертає його
        if not self.tail:
            return None
        
        last = self.tail
        self.remove(last)
        return last

class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity # Максимальна ємність кешу
        self.cache = {}
        self.list = DoublyLinkedList()

    def get(self, key):
        """
        Отримує значення за ключем з кешу.
        Якщо знайдено ("влучання"), переміщує елемент на початок.
        Якщо ні ("промах"), повертає -1.
        """
        if key in self.cache:
            node = self.cache[key]
            # Переміщуємо елемент на початок
            self.list.move_to_front(node)
            # Повертаємо значення 
            return node.data[1] 
        else:
            # Повертаємо -1, як вимагає завдання
            return -1

    def put(self, key, value):
        if key in self.cache:
            # Оновлення існуючого елемента
            node = self.cache[key]
            node.data = (key, value)
            self.list.move_to_front(node)
        else:
            # --- Додавання нового елемента ---
            if len(self.cache) >= self.capacity:
                # Якщо кеш повний
                last_node = self.list.remove_last()
                if last_node:
                    del self.cache[last_node.data[0]] 
            
            # Додаємо новий елемент на початок списку
            new_node = self.list.push(key, value)
            # І додаємо його у словник
            self.cache[key] = new_node


def range_sum_no_cache(array, left, right):
    # Функція 1: Обчислює суму діапазону БЕЗ кешу.
    return sum(array[left : right + 1])

def update_no_cache(array, index, value):
    # Функція 2: Оновлює елемент масиву БЕЗ кешу.

    array[index] = value

def range_sum_with_cache(array, left, right, cache):
    # Функція 3: Обчислює суму діапазону З кешем.
    key = (left, right)
    cached_sum = cache.get(key) 
    if cached_sum == -1:
        total = sum(array[left : right + 1])
        cache.put(key, total)
        return total
    else:
        return cached_sum

def update_with_cache(array, index, value, cache):
    # Функція 4: Оновлює елемент масиву ТА інвалідує кеш.
    array[index] = value

    keys_to_remove = []
    
    for (L, R) in cache.cache.keys():
        if L <= index <= R:
            keys_to_remove.append((L, R))
            
    for key in keys_to_remove:
        if key in cache.cache:
            node_to_remove = cache.cache.pop(key)
            cache.list.remove(node_to_remove)

# Тестування

def make_queries(n, q, hot_pool=30, p_hot=0.95, p_update=0.03):
    hot = [(random.randint(0, n//2), random.randint(n//2, n-1))
           for _ in range(hot_pool)]
    queries = []
    for _ in range(q):
        if random.random() < p_update:
            idx = random.randint(0, n-1)
            val = random.randint(1, 100)
            queries.append(("Update", idx, val))
        else:
            if random.random() < p_hot:
                left, right = random.choice(hot)
            else:
                left = random.randint(0, n-1)
                right = random.randint(left, n-1)
            queries.append(("Range", left, right))
    return queries

def main():

    # Параметри з завдання
    N = 100_000 # Розмір масиву
    Q = 50_000  # Кількість запитів
    K = 1000    # Ємність LRU-кешу
    
    print(f"Починаємо тестування з N={N} елементів, Q={Q} запитів, K={K} ємність кешу.")
    
    # 1. Створюємо початковий масив
    base_array = [random.randint(1, 100) for _ in range(N)]
    
    # 2. Генеруємо однаковий список запитів для обох тестів
    queries = make_queries(N, Q)
    print(f"Згенеровано {len(queries)} запитів.")
    
    # Тест 1: БЕЗ кешу 
    print("\nВиконується тест БЕЗ кешу...")
    array_no_cache = list(base_array) 
    
    start_time_no_cache = time.time() # Час початку
    
    for query in queries:
        op_type = query[0]
        if op_type == "Range":
            range_sum_no_cache(array_no_cache, query[1], query[2])
        elif op_type == "Update":
            update_no_cache(array_no_cache, query[1], query[2])
            
    end_time_no_cache = time.time() # Час кінця
    time_no_cache = end_time_no_cache - start_time_no_cache
    
    # Тест 2: З LRU-кешем
    print("Виконується тест З LRU-кешем...")
    array_with_cache = list(base_array)
    lru_cache = LRUCache(capacity=K)
    
    start_time_cache = time.time() # Новий старт
    
    for query in queries:
        op_type = query[0]
        if op_type == "Range":
            range_sum_with_cache(array_with_cache, query[1], query[2], lru_cache)
        elif op_type == "Update":
            update_with_cache(array_with_cache, query[1], query[2], lru_cache)
            
    end_time_cache = time.time() # Новий фініш
    time_with_cache = end_time_cache - start_time_cache
    
    # Результати
    print("\n--- Результати тестування ---")
    print(f"Без кешу : {time_no_cache:7.2f} c")
    print(f"LRU-кеш  : {time_with_cache:7.2f} c")
    
    if time_with_cache > 0:
        speedup = time_no_cache / time_with_cache
        print(f"Прискорення: x{speedup:.2f}")

if __name__ == "__main__":
    main()