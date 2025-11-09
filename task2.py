import random
import time
from typing import Dict, Deque
from collections import deque

class SlidingWindowRateLimiter:
    
    def __init__(self, window_size: int = 10, max_requests: int = 1):
        self.window_size = window_size
        self.max_requests = max_requests
        # Сховище: {user_id: deque([timestamp1, timestamp2, ...])}
        self.user_requests: Dict[str, Deque[float]] = {}

    def _cleanup_window(self, user_id: str, current_time: float) -> None:
        if user_id not in self.user_requests:
            return

        timestamps = self.user_requests[user_id]
        window_start = current_time - self.window_size
        
        # Видаляємо всі мітки, що старіші за початок вікна
        while timestamps and timestamps[0] <= window_start:
            timestamps.popleft()
            
        # Якщо вікно порожнє, видаляємо користувача для економії пам'яті
        if not timestamps:
            del self.user_requests[user_id]

    def can_send_message(self, user_id: str) -> bool:
        current_time = time.time()
        self._cleanup_window(user_id, current_time)
        
        if user_id not in self.user_requests:
            return True # Новий користувач або вікно чисте
        
        return len(self.user_requests[user_id]) < self.max_requests

    def record_message(self, user_id: str) -> bool:
        if self.can_send_message(user_id):
            current_time = time.time()
            
            if user_id not in self.user_requests:
                self.user_requests[user_id] = deque()
                
            self.user_requests[user_id].append(current_time)
            return True
        else:
            return False # Ліміт перевищено

    def time_until_next_allowed(self, user_id: str) -> float:

        # Повертає час (в секундах), який треба зачекати до наступного дозволеного повідомлення.
        current_time = time.time()
        self._cleanup_window(user_id, current_time)
        
        if user_id not in self.user_requests:
            return 0.0
            
        if len(self.user_requests[user_id]) < self.max_requests:
            return 0.0

        # Якщо ліміт вичерпано, чекати треба до моменту, коли помре найстаріше повідомлення у вікні
        oldest_timestamp_in_window = self.user_requests[user_id][0]
        window_end_time = oldest_timestamp_in_window + self.window_size
        wait_time = window_end_time - current_time
        
        return max(0.0, wait_time)

# Демонстрація роботи

def test_rate_limiter():
    # Створюємо rate limiter: вікно 10 секунд, 1 повідомлення
    limiter = SlidingWindowRateLimiter(window_size=10, max_requests=1)

    print("\n=== Симуляція потоку повідомлень ===")
    for message_id in range(1, 11):
        user_id = message_id % 5 + 1

        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))

        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")

        # Випадкова затримка від 0.1 до 1 секунди
        time.sleep(random.uniform(0.1, 1.0))

    # Чекаємо, поки вікно очиститься
    print("\nОчікуємо 4 секунди...")
    time.sleep(4)

    print("\n=== Нова серія повідомлень після очікування ===")
    for message_id in range(11, 21):
        user_id = message_id % 5 + 1
        result = limiter.record_message(str(user_id))
        wait_time = limiter.time_until_next_allowed(str(user_id))
        print(f"Повідомлення {message_id:2d} | Користувач {user_id} | "
              f"{'✓' if result else f'× (очікування {wait_time:.1f}с)'}")
        # Випадкова затримка від 0.1 до 1 секунди
        time.sleep(random.uniform(0.1, 1.0))

if __name__ == "__main__":
    test_rate_limiter()