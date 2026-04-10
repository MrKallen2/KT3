import functools
import logging
from datetime import datetime

# Настройка логирования
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')


def logger_decorator(func):
    """Декоратор для логирования операций."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logging.info(f"Вызов функции: {func.__name__} с аргументами {args}")
        return func(*args, **kwargs)

    return wrapper


def cache_decorator(func):
    """Кэширование результатов фильтрации."""
    cache = {}

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        key = str(args) + str(kwargs)
        if key not in cache:
            cache[key] = func(*args, **kwargs)
        return cache[key]

    return wrapper


def admin_only(func):
    """Проверка прав доступа."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        user_role = kwargs.get('role', 'user')
        if user_role != 'admin':
            print("Ошибка: Доступ запрещен. Только администратор может изменять статус.")
            return None
        return func(*args, **kwargs)

    return wrapper


def analyze_occupancy(bookings):
    """Анализ загрузки объектов (сколько броней на каждый объект)."""
    stats = {}
    for b in bookings:
        obj = b['object']
        stats[obj] = stats.get(obj, 0) + 1
    return stats


def find_overlaps(bookings):
    """Поиск пересечений по времени для одного объекта."""
    overlaps = []
    sorted_b = sorted(bookings, key=lambda x: (x['object'], x['start']))

    for i in range(len(sorted_b) - 1):
        curr, nxt = sorted_b[i], sorted_b[i + 1]
        if curr['object'] == nxt['object'] and curr['status'] == 'confirmed' and nxt['status'] == 'confirmed':
            if curr['end'] > nxt['start']:
                overlaps.append((curr['id'], nxt['id']))
    return overlaps