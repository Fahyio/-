"""
Модуль для работы с базой данных.

Предоставляет функциональность для хранения данных о погоде
в SQLite базе данных.
"""

import sqlite3
import os
from datetime import datetime
from typing import Optional, List, Dict, Any
from .models import WeatherData


class WeatherDatabase:
    """
    Класс для управления базой данных погоды.
    """

    def __init__(self, db_path: str = "weather_data.db"):
        """
        Инициализирует подключение к базе данных.

        Args:
            db_path (str): Путь к файлу базы данных
        """
        self.db_path = db_path
        self._init_database()

    def _init_database(self) -> None:
        """
        Инициализирует базу данных, создает таблицы если их нет.
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # Создаем таблицу для городов
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS cities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    latitude REAL,
                    longitude REAL,
                    country TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Создаем таблицу для данных о погоде
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS weather_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    city_id INTEGER NOT NULL,
                    temperature REAL NOT NULL,
                    description TEXT NOT NULL,
                    humidity INTEGER,
                    wind_speed REAL,
                    wind_direction TEXT,
                    pressure INTEGER,
                    feels_like REAL,
                    weather_code INTEGER,
                    timestamp TIMESTAMP NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (city_id) REFERENCES cities (id) ON DELETE CASCADE,
                    UNIQUE(city_id, timestamp)
                )
            """)

            # Создаем индекс для быстрого поиска по городу и времени
            cursor.execute("""
                CREATE INDEX IF NOT EXISTS idx_city_timestamp 
                ON weather_records(city_id, timestamp)
            """)

            conn.commit()

    def add_city(self, name: str, latitude: Optional[float] = None,
                 longitude: Optional[float] = None, country: Optional[str] = None) -> int:
        """
        Добавляет город в базу данных.

        Args:
            name (str): Название города
            latitude (float, optional): Широта
            longitude (float, optional): Долгота
            country (str, optional): Страна

        Returns:
            int: ID добавленного города
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            try:
                cursor.execute("""
                    INSERT OR IGNORE INTO cities (name, latitude, longitude, country)
                    VALUES (?, ?, ?, ?)
                """, (name, latitude, longitude, country))

                # Получаем ID города
                cursor.execute("SELECT id FROM cities WHERE name = ?", (name,))
                result = cursor.fetchone()

                conn.commit()
                return result[0] if result else None

            except sqlite3.Error as e:
                conn.rollback()
                raise e

    def get_city_id(self, name: str) -> Optional[int]:
        """
        Получает ID города по названию.

        Args:
            name (str): Название города

        Returns:
            Optional[int]: ID города или None если не найден
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id FROM cities WHERE name = ?", (name,))
            result = cursor.fetchone()
            return result[0] if result else None

    def save_weather_data(self, weather_data: WeatherData) -> int:
        """
        Сохраняет данные о погоде в базу данных.

        Args:
            weather_data (WeatherData): Данные о погоде

        Returns:
            int: ID сохраненной записи
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # Получаем или создаем запись о городе
            city_id = self.get_city_id(weather_data.city)
            if not city_id:
                city_id = self.add_city(
                    name=weather_data.city,
                    latitude=weather_data.coordinates[0] if weather_data.coordinates else None,
                    longitude=weather_data.coordinates[1] if weather_data.coordinates else None
                )

            # Сохраняем данные о погоде
            cursor.execute("""
                INSERT OR REPLACE INTO weather_records 
                (city_id, temperature, description, humidity, wind_speed, 
                 wind_direction, pressure, feels_like, weather_code, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                city_id,
                weather_data.temperature,
                weather_data.description,
                weather_data.humidity,
                weather_data.wind_speed,
                weather_data.wind_direction,
                getattr(weather_data, 'pressure', None),
                getattr(weather_data, 'feels_like', None),
                weather_data.weather_code,
                weather_data.timestamp if hasattr(weather_data, 'timestamp') else datetime.now()
            ))

            record_id = cursor.lastrowid
            conn.commit()
            return record_id

    def get_weather_history(self, city: str, limit: int = 10,
                            days_back: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Получает историю погоды для города.

        Args:
            city (str): Название города
            limit (int): Максимальное количество записей
            days_back (int, optional): Количество дней назад

        Returns:
            List[Dict[str, Any]]: Список записей о погоде
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # Базовый запрос
            query = """
                SELECT 
                    wr.temperature,
                    wr.description,
                    wr.humidity,
                    wr.wind_speed,
                    wr.wind_direction,
                    wr.pressure,
                    wr.feels_like,
                    wr.weather_code,
                    wr.timestamp,
                    c.name as city_name,
                    c.latitude,
                    c.longitude
                FROM weather_records wr
                JOIN cities c ON wr.city_id = c.id
                WHERE c.name = ?
            """

            params = [city]

            # Добавляем фильтр по времени если нужно
            if days_back:
                query += " AND wr.timestamp >= datetime('now', ?)"
                params.append(f'-{days_back} days')

            query += " ORDER BY wr.timestamp DESC LIMIT ?"
            params.append(limit)

            cursor.execute(query, params)
            results = cursor.fetchall()

            # Преобразуем в список словарей
            history = []
            for row in results:
                history.append({
                    'city': row[9],
                    'temperature': row[0],
                    'description': row[1],
                    'humidity': row[2],
                    'wind_speed': row[3],
                    'wind_direction': row[4],
                    'pressure': row[5],
                    'feels_like': row[6],
                    'weather_code': row[7],
                    'timestamp': row[8],
                    'coordinates': (row[10], row[11]) if row[10] and row[11] else None
                })

            return history

    def get_last_weather(self, city: str) -> Optional[WeatherData]:
        """
        Получает последние данные о погоде для города.

        Args:
            city (str): Название города

        Returns:
            Optional[WeatherData]: Объект WeatherData или None
        """
        history = self.get_weather_history(city, limit=1)

        if not history:
            return None

        data = history[0]
        return WeatherData(
            city=data['city'],
            temperature=data['temperature'],
            description=data['description'],
            humidity=data['humidity'],
            wind_speed=data['wind_speed'],
            wind_direction=data['wind_direction'],
            weather_code=data['weather_code'],
            coordinates=data['coordinates']
        )

    def get_all_cities(self) -> List[str]:
        """
        Получает список всех городов в базе данных.

        Returns:
            List[str]: Список названий городов
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM cities ORDER BY name")
            results = cursor.fetchall()
            return [row[0] for row in results]

    def get_average_temperature(self, city: str, days: int = 7) -> Optional[float]:
        """
        Вычисляет среднюю температуру за указанный период.

        Args:
            city (str): Название города
            days (int): Количество дней

        Returns:
            Optional[float]: Средняя температура или None если данных нет
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            cursor.execute("""
                SELECT AVG(wr.temperature)
                FROM weather_records wr
                JOIN cities c ON wr.city_id = c.id
                WHERE c.name = ? 
                AND wr.timestamp >= datetime('now', ?)
            """, (city, f'-{days} days'))

            result = cursor.fetchone()
            return result[0] if result[0] is not None else None

    def delete_city_history(self, city: str) -> int:
        """
        Удаляет всю историю погоды для города.

        Args:
            city (str): Название города

        Returns:
            int: Количество удаленных записей
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT id FROM cities WHERE name = ?", (city,))
            result = cursor.fetchone()

            if not result:
                return 0

            city_id = result[0]
            cursor.execute("DELETE FROM weather_records WHERE city_id = ?", (city_id,))
            cursor.execute("DELETE FROM cities WHERE id = ?", (city_id,))

            deleted_count = cursor.rowcount
            conn.commit()
            return deleted_count

    def close(self) -> None:
        """
        Закрывает соединение с базой данных.
        """
        pass  # SQLite автоматически закрывает соединение

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()