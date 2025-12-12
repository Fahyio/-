"""
Модели данных для погодного приложения.
"""

from datetime import datetime


class WeatherData:
    def __init__(self, city, temperature, description, humidity=None, wind_speed=None,
                 wind_direction=None, weather_code=None, coordinates=None):
        self.city = city
        self.temperature = temperature
        self.description = description
        self.humidity = humidity
        self.wind_speed = wind_speed
        self.wind_direction = wind_direction
        self.weather_code = weather_code
        self.coordinates = coordinates
        self.timestamp = datetime.now()

    def to_dict(self):
        """Преобразуем объект в словарь."""
        return {
            'город': self.city,
            'температура': self.temperature,
            'описание': self.description,
            'влажность': self.humidity,
            'скорость_ветра': self.wind_speed,
            'направление_ветра': self.wind_direction,
            'код_погоды': self.weather_code,
            'координаты': self.coordinates,
            'timestamp': self.timestamp.isoformat()
        }

    @classmethod
    def from_dict(cls, data):
        """Создает объект WeatherData из словаря."""
        # Обрабатываем разные варианты ключей
        city = data.get('город') or data.get('city')
        temperature = data.get('температура') or data.get('temperature')
        description = data.get('описание') or data.get('description')
        humidity = data.get('влажность') or data.get('humidity')
        wind_speed = data.get('скорость_ветра') or data.get('wind_speed')
        wind_direction = data.get('направление_ветра') or data.get('wind_direction')
        weather_code = data.get('код_погоды') or data.get('weather_code')
        coordinates = data.get('координаты') or data.get('coordinates')

        obj = cls(
            city=city,
            temperature=temperature,
            description=description,
            humidity=humidity,
            wind_speed=wind_speed,
            wind_direction=wind_direction,
            weather_code=weather_code,
            coordinates=coordinates
        )

        # Устанавливаем timestamp если он есть
        if 'timestamp' in data:
            obj.timestamp = datetime.fromisoformat(data['timestamp'])

        return obj

    def __repr__(self):
        return f"WeatherData(city={self.city}, temp={self.temperature}°C, desc={self.description})"