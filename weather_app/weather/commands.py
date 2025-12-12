"""
Модуль обработчиков команд.

Содержит функции для обработки различных команд приложения погоды.
"""

import sys
from typing import Any
from argparse import Namespace
from .api import WeatherAPI
from .cache import WeatherCache
from .parser import validate_args
from .database import WeatherDatabase
from .db_commands import (
    db_history_command,
    db_cities_command,
    db_stats_command,
    db_clear_command
)


def handle_command(args: Namespace) -> None:
    """
    Основной обработчик команд приложения.

    Определяет, какую команду выполнить на основе аргументов
    и вызывает соответствующий обработчик.

    Args:
        args (Namespace): Аргументы командной строки

    Raises:
        SystemExit: При ошибках валидации аргументов
    """
    # Проверяем аргументы
    errors = validate_args(args)
    if errors:
        for error in errors:
            print(f"Ошибка: {error}", file=sys.stderr)
        sys.exit(1)

    # Выполняем команду
    if args.clear_cache:
        clear_cache_command()
    elif args.db_history:
        db_history_command(args.db_history, limit=args.limit, days=args.days)
    elif args.db_cities:
        db_cities_command()
    elif args.db_stats:
        if args.db_stats is True:  # Если вызвано без аргумента
            db_stats_command(days=args.days)
        else:  # Если указан город
            db_stats_command(city=args.db_stats, days=args.days)
    elif args.db_clear:
        if args.db_clear is True:  # Если вызвано без аргумента
            db_clear_command()
        else:  # Если указан город
            db_clear_command(city=args.db_clear)
    elif args.city:
        weather_command(args.city, args.format, args.force)
    else:
        print("Ошибка: не указана команда.", file=sys.stderr)
        sys.exit(1)


def weather_command(city: str, output_format: str = "short", force: bool = False) -> None:
    """
    Обработчик команды получения информации о погоде.

    Args:
        city (str): Название города
        output_format (str): Формат вывода (short/detailed)
        force (bool): Принудительное обновление данных

    Raises:
        SystemExit: При критических ошибках
    """
    cache = WeatherCache()
    api = WeatherAPI()

    weather_data = None

    # Пробуем получить данные из кэша, если не принудительное обновление
    if not force:
        weather_data = cache.get(city)

    # Если данных нет в кэше или они устарели, получаем из API
    if not weather_data:
        try:
            weather_data = api.get_weather(city)
            # Сохраняем в кэш
            cache.set(city, weather_data)

            # Сохраняем в базу данных
            try:
                db = WeatherDatabase()
                db.save_weather_data(weather_data)
            except Exception as db_error:
                print(f"⚠️  Внимание: не удалось сохранить в базу данных: {db_error}")

        except Exception as e:
            print(f"Ошибка при получении данных: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        # Данные из кэша, проверяем и сохраняем в БД если нужно
        try:
            db = WeatherDatabase()
            # Проверяем, есть ли уже такая запись в БД
            last_record = db.get_last_weather(city)
            if not last_record or last_record.timestamp != weather_data.timestamp:
                db.save_weather_data(weather_data)
        except Exception as db_error:
            print(f"⚠️  Внимание: не удалось сохранить в базу данных: {db_error}")

    # Выводим результат
    if output_format == "detailed":
        print_detailed_weather(weather_data)
    else:
        print_short_weather(weather_data)


def clear_cache_command() -> None:
    """
    Обработчик команды очистки кэша.
    """
    cache = WeatherCache()
    cache.clear()


def print_short_weather(weather_data: Any) -> None:
    """
    Выводит краткую информацию о погоде.

    Args:
        weather_data (WeatherData): Данные о погоде
    """
    print(f"\nПогода в {weather_data.city}:")
    print(f"Температура: {weather_data.temperature:+.1f}°C")

    if weather_data.description:
        print(f"Условия: {weather_data.description}")

    if weather_data.humidity is not None:
        print(f"Влажность: {weather_data.humidity}%")

    if weather_data.wind_speed is not None:
        print(f"Скорость ветра: {weather_data.wind_speed} м/с")

    if weather_data.wind_direction:
        print(f"Направление ветра: {weather_data.wind_direction}")

    # Показываем информацию о сохранении в БД
    if hasattr(weather_data, 'timestamp') and weather_data.timestamp:
        print(f"📅 Данные сохранены в {weather_data.timestamp.strftime('%H:%M:%S')}")


def print_detailed_weather(weather_data: Any) -> None:
    """
    Выводит подробную информацию о погоде.

    Args:
        weather_data (WeatherData): Данные о погоде
    """
    print(f"\n{'=' * 50}")
    print(f"📊 Детальная информация о погоде")
    print(f"{'=' * 50}")
    print(f"🏙️  Город: {weather_data.city}")
    print(f"🌡️  Температура: {weather_data.temperature:+.1f}°C")

    if weather_data.description:
        print(f"☁️  Погодные условия: {weather_data.description}")

    if weather_data.humidity is not None:
        print(f"💧 Влажность: {weather_data.humidity}%")

    if weather_data.wind_speed is not None:
        print(f"💨 Скорость ветра: {weather_data.wind_speed:.1f} м/с")

    if weather_data.wind_direction:
        print(f"🧭 Направление ветра: {weather_data.wind_direction}")

    if weather_data.weather_code is not None:
        print(f"🔢 Код погоды: {weather_data.weather_code}")

    if weather_data.coordinates:
        print(f"📍 Координаты: {weather_data.coordinates}")

    if hasattr(weather_data, 'timestamp') and weather_data.timestamp:
        print(f"🕒 Время обновления: {weather_data.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")

    # Информация о базе данных
    try:
        db = WeatherDatabase()
        history_count = len(db.get_weather_history(weather_data.city, limit=100))
        if history_count > 0:
            print(f"💾 Записей в истории: {history_count}")
    except:
        pass

    print(f"{'=' * 50}")


def backup_database_command(backup_path: str = "weather_data_backup.db") -> None:
    """
    Создает резервную копию базы данных.

    Args:
        backup_path (str): Путь для сохранения резервной копии
    """
    import shutil
    import os

    try:
        if os.path.exists("weather_data.db"):
            shutil.copy2("weather_data.db", backup_path)
            print(f"✅ Резервная копия создана: {backup_path}")
        else:
            print("❌ Файл базы данных не найден.")
    except Exception as e:
        print(f"❌ Ошибка при создании резервной копии: {e}")


def restore_database_command(backup_path: str = "weather_data_backup.db") -> None:
    """
    Восстанавливает базу данных из резервной копии.

    Args:
        backup_path (str): Путь к резервной копии
    """
    import shutil
    import os

    try:
        if os.path.exists(backup_path):
            shutil.copy2(backup_path, "weather_data.db")
            print(f"✅ База данных восстановлена из: {backup_path}")
        else:
            print("❌ Файл резервной копии не найден.")
    except Exception as e:
        print(f"❌ Ошибка при восстановлении базы данных: {e}")