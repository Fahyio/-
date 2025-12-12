"""
Команды для работы с базой данных.
"""

import sys
from .database import WeatherDatabase
from .models import WeatherData


def db_history_command(city: str, limit: int = 10, days: int = None) -> None:
    """
    Показывает историю погоды для города из базы данных.

    Args:
        city (str): Название города
        limit (int): Максимальное количество записей
        days (int, optional): Количество дней для фильтрации
    """
    db = WeatherDatabase()

    try:
        history = db.get_weather_history(city, limit=limit, days_back=days)

        if not history:
            print(f"История погоды для города '{city}' не найдена.")
            return

        print(f"\n📊 История погоды для {city} (последние {len(history)} записей):")
        print("=" * 60)

        for i, record in enumerate(history, 1):
            print(f"\nЗапись #{i}:")
            print(f"  Дата: {record['timestamp']}")
            print(f"  Температура: {record['temperature']:+.1f}°C")
            print(f"  Описание: {record['description']}")

            if record['humidity']:
                print(f"  Влажность: {record['humidity']}%")

            if record['wind_speed']:
                print(f"  Ветер: {record['wind_speed']} м/с", end="")
                if record['wind_direction']:
                    print(f", направление: {record['wind_direction']}")
                else:
                    print()

        print("\n" + "=" * 60)

    except Exception as e:
        print(f"Ошибка при получении истории: {e}", file=sys.stderr)
        sys.exit(1)


def db_cities_command() -> None:
    """
    Показывает список всех городов в базе данных.
    """
    db = WeatherDatabase()

    try:
        cities = db.get_all_cities()

        if not cities:
            print("База данных пуста. Используйте приложение для добавления городов.")
            return

        print(f"\n🏙️  Города в базе данных ({len(cities)}):")
        print("=" * 40)

        for i, city in enumerate(cities, 1):
            print(f"{i:3}. {city}")

        print("=" * 40)

    except Exception as e:
        print(f"Ошибка при получении списка городов: {e}", file=sys.stderr)
        sys.exit(1)


def db_stats_command(city: str = None, days: int = 7) -> None:
    """
    Показывает статистику по погоде.

    Args:
        city (str, optional): Название города
        days (int): Количество дней для анализа
    """
    db = WeatherDatabase()

    try:
        if city:
            # Статистика для конкретного города
            avg_temp = db.get_average_temperature(city, days)
            history = db.get_weather_history(city, limit=50, days_back=days)

            if not history:
                print(f"Нет данных для города '{city}' за последние {days} дней.")
                return

            print(f"\n📈 Статистика для {city} за последние {days} дней:")
            print("=" * 50)

            if avg_temp is not None:
                print(f"Средняя температура: {avg_temp:+.1f}°C")

            temperatures = [record['temperature'] for record in history]
            print(f"Минимальная температура: {min(temperatures):+.1f}°C")
            print(f"Максимальная температура: {max(temperatures):+.1f}°C")

            print(f"Количество записей: {len(history)}")

        else:
            # Общая статистика
            cities = db.get_all_cities()

            if not cities:
                print("База данных пуста.")
                return

            print(f"\n📊 Общая статистика ({len(cities)} городов):")
            print("=" * 50)

            for city_name in cities[:10]:  # Ограничим вывод
                avg_temp = db.get_average_temperature(city_name, days)
                if avg_temp is not None:
                    print(f"{city_name:20}: {avg_temp:+.1f}°C (средняя за {days} дн.)")

        print("=" * 50)

    except Exception as e:
        print(f"Ошибка при получении статистики: {e}", file=sys.stderr)
        sys.exit(1)


def db_clear_command(city: str = None) -> None:
    """
    Очищает базу данных.

    Args:
        city (str, optional): Очистить только для указанного города
    """
    db = WeatherDatabase()

    try:
        if city:
            deleted = db.delete_city_history(city)
            print(f"Удалено {deleted} записей для города '{city}'.")
        else:
            # Полная очистка
            import os
            db_path = "weather_data.db"
            if os.path.exists(db_path):
                os.remove(db_path)
                print("База данных полностью очищена.")
            else:
                print("Файл базы данных не существует.")

    except Exception as e:
        print(f"Ошибка при очистке базы данных: {e}", file=sys.stderr)
        sys.exit(1)