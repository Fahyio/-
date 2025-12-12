import unittest
import sys
import os


class TestBasicImports(unittest.TestCase):
    """Базовые тесты импортов."""

    def test_import_weather_api(self):
        """Тест импорта WeatherAPI."""
        from weather.api import WeatherAPI
        self.assertTrue(hasattr(WeatherAPI, '__init__'))

    def test_import_weather_models(self):
        """Тест импорта WeatherData."""
        from weather.models import WeatherData
        self.assertTrue(hasattr(WeatherData, '__init__'))

    def test_api_creation(self):
        """Тест создания объекта API."""
        from weather.api import WeatherAPI
        api = WeatherAPI()
        self.assertIsNotNone(api)
        self.assertEqual(api.timeout, 5)

    def test_weather_data_creation(self):
        """Тест создания объекта WeatherData."""
        from weather.models import WeatherData
        data = WeatherData(
            city="Москва",
            temperature=20.0,
            description="ясно"
        )
        self.assertEqual(data.city, "Москва")
        self.assertEqual(data.temperature, 20.0)
        self.assertEqual(data.description, "ясно")


class TestBasicFunctionality(unittest.TestCase):
    """Базовые тесты функциональности."""

    def test_wind_direction_basic(self):
        """Тест базового преобразования направления ветра."""
        from weather.api import WeatherAPI
        api = WeatherAPI()

        # Север
        self.assertEqual(api.get_wind_direction(0), "С")
        self.assertEqual(api.get_wind_direction(360), "С")

        # Восток
        self.assertEqual(api.get_wind_direction(90), "В")

    def test_to_dict_method(self):
        """Тест метода to_dict."""
        from weather.models import WeatherData
        data = WeatherData(
            city="Москва",
            temperature=20.0,
            description="ясно"
        )
        result = data.to_dict()
        self.assertIn('город', result)
        self.assertEqual(result['город'], "Москва")


if __name__ == '__main__':
    unittest.main()