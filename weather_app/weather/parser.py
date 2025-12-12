"""
Модуль для обработки аргументов командной строки.

Предоставляет функциональность для создания и настройки парсера
аргументов командной строки с помощью библиотеки argparse.
"""

import argparse
from typing import List


def create_parser() -> argparse.ArgumentParser:
    """
    Создает и настраивает парсер аргументов командной строки.

    Returns:
        argparse.ArgumentParser: Настроенный объект парсера
    """
    parser = argparse.ArgumentParser(
        description="Консольное приложение для получения информации о погоде",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  # Основные команды
  python main.py --city "Москва"
  python main.py --city "Санкт-Петербург" --format detailed
  python main.py --city "Казань" --force
  python main.py --clear-cache

  # Работа с базой данных
  python main.py --db-history "Москва"
  python main.py --db-history "Москва" --days 30 --limit 20
  python main.py --db-cities
  python main.py --db-stats
  python main.py --db-stats "Москва" --days 14
  python main.py --db-clear "Москва"
  python main.py --db-clear

  # Получение погоды с сохранением в БД
  python main.py --city "Москва" --save-to-db
        """
    )

    # Основная группа аргументов
    parser.add_argument(
        "-c", "--city",
        type=str,
        help="Название города для получения информации о погоде",
        metavar="ГОРОД"
    )

    parser.add_argument(
        "-f", "--format",
        choices=["short", "detailed"],
        default="short",
        help="Формат вывода информации (краткий или подробный)",
        metavar="ФОРМАТ"
    )

    # Флаги
    parser.add_argument(
        "--force",
        action="store_true",
        help="Принудительное обновление данных (игнорировать кэш)"
    )

    parser.add_argument(
        "--clear-cache",
        action="store_true",
        help="Очистить кэш данных о погоде"
    )

    parser.add_argument(
        "--save-to-db",
        action="store_true",
        help="Сохранить полученные данные в базу данных"
    )

    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 1.0.0"
    )

    # Группа аргументов для работы с базой данных
    db_group = parser.add_argument_group(
        'Работа с базой данных',
        'Команды для работы с историей погоды и статистикой'
    )

    db_group.add_argument(
        "--db-history",
        type=str,
        help="Показать историю погоды для города из базы данных",
        metavar="ГОРОД"
    )

    db_group.add_argument(
        "--db-cities",
        action="store_true",
        help="Показать список всех городов в базе данных"
    )

    db_group.add_argument(
        "--db-stats",
        nargs='?',
        const=True,
        help="Показать статистику по погоде (для всех городов или указанного)",
        metavar="ГОРОД"
    )

    db_group.add_argument(
        "--db-clear",
        nargs='?',
        const=True,
        help="Очистить базу данных (полностью или для указанного города)",
        metavar="ГОРОД"
    )

    db_group.add_argument(
        "--days",
        type=int,
        default=7,
        help="Количество дней для анализа истории (по умолчанию: 7)",
        metavar="ДНЕЙ"
    )

    db_group.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Максимальное количество записей в истории (по умолчанию: 10)",
        metavar="ЗАПИСЕЙ"
    )

    # Группа для резервного копирования
    backup_group = parser.add_argument_group(
        'Резервное копирование',
        'Команды для создания и восстановления резервных копий базы данных'
    )

    backup_group.add_argument(
        "--db-backup",
        type=str,
        nargs='?',
        const="weather_data_backup.db",
        help="Создать резервную копию базы данных (путь или имя файла)",
        metavar="ФАЙЛ"
    )

    backup_group.add_argument(
        "--db-restore",
        type=str,
        nargs='?',
        const="weather_data_backup.db",
        help="Восстановить базу данных из резервной копии (путь или имя файла)",
        metavar="ФАЙЛ"
    )

    return parser


def validate_args(args: argparse.Namespace) -> List[str]:
    """
    Проверяет корректность аргументов командной строки.

    Args:
        args (argparse.Namespace): Аргументы командной строки

    Returns:
        List[str]: Список сообщений об ошибках (пустой, если ошибок нет)
    """
    errors = []

    # Список основных команд
    main_commands = [
        args.city,
        args.clear_cache,
        args.db_history,
        args.db_cities,
        args.db_stats,
        args.db_clear,
        args.db_backup,
        args.db_restore
    ]

    # Проверяем, что указана хотя бы одна команда
    if not any(main_commands):
        errors.append("Не указана команда. Используйте --help для просмотра доступных команд")

    # Проверяем конфликты команд
    command_count = sum(1 for cmd in main_commands if cmd)
    if command_count > 1:
        errors.append("Можно использовать только одну команду за раз")

    # Проверяем дополнительные параметры для команд
    if args.city:
        if len(args.city.strip()) < 2:
            errors.append("Название города должно содержать не менее 2 символов")

    if args.db_history and not args.db_history.strip():
        errors.append("Для --db-history необходимо указать название города")

    if args.days and args.days <= 0:
        errors.append("Количество дней должно быть положительным числом")

    if args.limit and args.limit <= 0:
        errors.append("Лимит записей должен быть положительным числом")

    # Проверяем, что параметры дней и лимита используются только с соответствующими командами
    if args.days != 7 and not (args.db_history or args.db_stats):
        errors.append("Параметр --days можно использовать только с --db-history или --db-stats")

    if args.limit != 10 and not args.db_history:
        errors.append("Параметр --limit можно использовать только с --db-history")

    return errors