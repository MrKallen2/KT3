import re
import random
from datetime import datetime, timedelta
from utils import logger_decorator, cache_decorator, admin_only, analyze_occupancy, find_overlaps

FILENAME = "bookings.txt"


# 1. Генерация данных
def generate_bookings(count=10):
    objects = ["Room-101", "Room-102", "Bike-01", "Laptop-A"]
    statuses = ["confirmed", "canceled"]

    with open(FILENAME, "w", encoding="utf-8") as f:
        for i in range(1, count + 1):
            b_id = f"BK-{1000 + i}"
            client_id = f"CLI-{random.randint(50, 99)}"
            days_offset = random.randint(1, 30)
            start = datetime.now() + timedelta(days=days_offset)
            end = start + timedelta(days=random.randint(1, 5))
            obj = random.choice(objects)
            status = random.choice(statuses)

            line = f"ID:{b_id} | DATE:{start.strftime('%Y-%m-%d')}/{end.strftime('%Y-%m-%d')} | OBJ:{obj} | CLIENT:{client_id} | STATUS:{status}\n"
            f.writelines(line)
    print(f"Сгенерировано {count} записей в {FILENAME}")


# 2. Парсинг и Регулярные выражения
@logger_decorator
def parse_bookings():
    bookings = []
    # Регулярное выражение для извлечения всех полей
    pattern = r"ID:(?P<id>BK-\d+) \| DATE:(?P<start>[\d-]+)/(?P<end>[\d-]+) \| OBJ:(?P<object>[\w-]+) \| CLIENT:(?P<client>[\w-]+) \| STATUS:(?P<status>\w+)"

    try:
        with open(FILENAME, "r", encoding="utf-8") as f:
            for line in f:
                match = re.search(pattern, line)
                if match:
                    data = match.groupdict()
                    # Валидация дат
                    data['start'] = datetime.strptime(data['start'], '%Y-%m-%d')
                    data['end'] = datetime.strptime(data['end'], '%Y-%m-%d')
                    bookings.append(data)
    except FileNotFoundError:
        print("Файл не найден.")
    return bookings


# 3. Фильтрация и встроенные функции
@cache_decorator
def filter_bookings(bookings, status=None, obj=None):
    result = bookings
    if status:
        result = [b for b in result if b['status'] == status]
    if obj:
        result = [b for b in result if b['object'] == obj]
    return result


@admin_only
def cancel_booking(booking_id, role='user'):
    """Пример функции с проверкой прав доступа."""
    print(f"Бронирование {booking_id} успешно отменено администратором.")
    return True


# --- Исполнение ---
if __name__ == "__main__":
    # Создаем файл
    generate_bookings(15)

    # Читаем и парсим
    all_data = parse_bookings()

    # Встроенная функция: подсчет по статусу
    confirmed_count = len([b for b in all_data if b['status'] == 'confirmed'])
    print(f"\nВсего подтвержденных броней: {confirmed_count}")

    # Рукописная функция: анализ загрузки
    occupancy = analyze_occupancy(all_data)
    print(f"Загрузка объектов: {occupancy}")

    # Поиск пересечений
    overlaps = find_overlaps(all_data)
    if overlaps:
        print(f"Найдены конфликты (пересечения): {overlaps}")
    else:
        print("Конфликтов дат не обнаружено.")

    # Демонстрация декоратора доступа
    print("\nПопытка отмены пользователем:")
    cancel_booking("BK-1001", role='user')

    print("\nПопытка отмены администратором:")
    cancel_booking("BK-1001", role='admin')