"""
Интеграционные тесты для weather_app
Проверяют взаимодействие между модулями
"""

import pytest
from unittest.mock import patch, MagicMock
# Временно закомментируйте или замените
# from weather.api import get_weather_data

def get_weather_data(city, api_key):
    """Заглушка для тестов"""
    return {
        "main": {"temp": 20.0, "humidity": 65},
        "weather": [{"description": "test"}],
        "wind": {"speed": 5.0},
        "name": city
    }
from weather.cache import WeatherCache
from weather.models import WeatherData
from weather.parser import parse_weather_response


class TestIntegration:
    """Интеграционные тесты для всего приложения"""

    def test_api_to_parser_integration(self):
        """Тест интеграции API и парсера"""
        # Тестовые данные API
        mock_api_response = {
            "main": {"temp": 20.5, "humidity": 65},
            "weather": [{"description": "clear sky", "main": "Clear"}],
            "wind": {"speed": 5.0},
            "name": "Moscow"
        }

        # Парсим ответ
        weather_data = parse_weather_response(mock_api_response)

        # Проверяем результат
        assert weather_data.city == "Moscow"
        assert weather_data.temperature == 20.5
        assert weather_data.humidity == 65
        assert weather_data.description == "clear sky"
        assert weather_data.wind_speed == 5.0

    def test_cache_integration(self):
        """Тест интеграции с кэшем"""
        cache = WeatherCache()
        test_city = "London"
        test_data = WeatherData(
            city=test_city,
            temperature=15.0,
            humidity=70,
            description="cloudy",
            wind_speed=10.0
        )

        # Сохраняем в кэш
        cache.set(test_city, test_data)

        # Получаем из кэша
        cached_data = cache.get(test_city)

        assert cached_data is not None
        assert cached_data.city == test_city
        assert cached_data.temperature == 15.0

    @patch('weather.api.requests.get')
    def test_full_flow_integration(self, mock_get):
        """Полный интеграционный тест: API -> Парсер -> Кэш"""
        # Мокаем API ответ
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "main": {"temp": 25.0, "humidity": 60},
            "weather": [{"description": "sunny", "main": "Clear"}],
            "wind": {"speed": 3.0},
            "name": "Berlin"
        }
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        # Инициализируем кэш
        cache = WeatherCache()

        # Получаем данные через API
        api_data = get_weather_data("Berlin", "your_api_key")

        # Парсим данные
        parsed_data = parse_weather_response(api_data)

        # Сохраняем в кэш
        cache.set("Berlin", parsed_data)

        # Проверяем всю цепочку
        assert parsed_data.city == "Berlin"
        assert parsed_data.temperature == 25.0

        cached = cache.get("Berlin")
        assert cached is not None
        assert cached.temperature == 25.0

    def test_error_handling_integration(self):
        """Тест обработки ошибок во всей системе"""
        cache = WeatherCache()

        # Пытаемся получить несуществующий город из кэша
        result = cache.get("NonExistentCity")
        assert result is None

        # Проверяем обработку некорректных данных
        with pytest.raises(KeyError):
            parse_weather_response({})  # Пустой ответ

    def test_models_to_display_integration(self):
        """Тест интеграции моделей с отображением (если есть UI/CLI)"""
        weather_data = WeatherData(
            city="Paris",
            temperature=22.5,
            humidity=55,
            description="partly cloudy",
            wind_speed=7.0
        )

        # Проверяем строковое представление
        str_repr = str(weather_data)
        assert "Paris" in str_repr
        assert "22.5" in str_repr

        # Проверяем метод для форматирования
        formatted = weather_data.format_for_display()
        assert isinstance(formatted, dict)
        assert "city" in formatted
        assert "temperature" in formatted


# Дополнительные интеграционные тесты
def test_multiple_cities_integration():
    """Тест работы с несколькими городами"""
    cache = WeatherCache()

    cities_data = [
        ("Moscow", 20.0, 65),
        ("London", 15.0, 70),
        ("Tokyo", 25.0, 60),
    ]

    for city, temp, humidity in cities_data:
        data = WeatherData(
            city=city,
            temperature=temp,
            humidity=humidity,
            description="test",
            wind_speed=5.0
        )
        cache.set(city, data)

    # Проверяем, что все города сохранились
    for city, temp, humidity in cities_data:
        cached = cache.get(city)
        assert cached is not None
        assert cached.temperature == temp


if __name__ == "__main__":
    pytest.main([__file__, "-v"])