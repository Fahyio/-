#!/usr/bin/env python3
"""
Тестирование модуля weather.api

Тесты проверяют корректность работы класса WeatherAPI
и его взаимодействие с внешним API.
"""
import unittest
from weather.api import WeatherAPI
from weather.models import WeatherData


class TestWeatherAPI(unittest.TestCase):
    """
    Тесты для класса WeatherAPI.
    """

    def setUp(self):
        """Подготовка перед каждым тестом."""
        self.api = WeatherAPI(timeout=5)

    def test_initialization(self):
        """Тест инициализации класса WeatherAPI."""
        # Проверяем значения по умолчанию
        self.assertEqual(self.api.BASE_URL, "https://api.open-meteo.com/v1/forecast")
        self.assertEqual(self.api.TIMEOUT, 10)  # Всегда должно быть 10

        # Проверяем кастомный timeout (но TIMEOUT остается 10)
        api_custom = WeatherAPI(timeout=30)
        self.assertEqual(api_custom.timeout, 30)
        self.assertEqual(api_custom.TIMEOUT, 10)

        # Проверяем что создана сессия
        self.assertIsNotNone(self.api.session)

    def test_get_city_coordinates_existing_city(self):
        """Тест получения координат существующего города."""
        test_cases = [
            ("москва", (55.7558, 37.6176)),
            ("Москва", (55.7558, 37.6176)),
            ("МОСКВА", (55.7558, 37.6176)),
            ("санкт-петербург", (59.9343, 30.3351)),
            ("Казань", (55.8304, 49.0661)),
            ("Сочи", (43.5855, 39.7231)),
            ("Екатеринбург", (56.8389, 60.6057)),
        ]

        for city_name, expected_coords in test_cases:
            with self.subTest(city=city_name):
                result = self.api.get_city_coordinates(city_name)
                self.assertIsNotNone(result)
                self.assertEqual(len(result), 2)
                self.assertAlmostEqual(result[0], expected_coords[0], places=4)
                self.assertAlmostEqual(result[1], expected_coords[1], places=4)

    def test_get_city_coordinates_unknown_city(self):
        """Тест получения координат неизвестного города (должен вернуть None)."""
        unknown_cities = ["Нью-Йорк", "Токио", "Лондон", "Париж", "hbe-hopx", "towao"]

        for city in unknown_cities:
            with self.subTest(city=city):
                result = self.api.get_city_coordinates(city)
                self.assertIsNone(result)

    def test_get_city_coordinates_empty_city(self):
        """Тест получения координат пустого города."""
        with self.assertRaises(ValueError) as context:
            self.api.get_city_coordinates("")
        self.assertIn("cannot be empty", str(context.exception))

    def test_get_wind_direction(self):
        """Тест преобразования направления ветра из градусов в текст."""
        test_cases = [
            (0, "С"),
            (22.4, "С"),
            (22.5, "СВ"),
            (45, "СВ"),
            (67.5, "В"),
            (90, "В"),
            (112.5, "ЮВ"),
            (135, "ЮВ"),
            (157.5, "Ю"),
            (180, "Ю"),
            (202.5, "ЮЗ"),
            (225, "ЮЗ"),
            (247.5, "З"),
            (270, "З"),
            (292.5, "СЗ"),
            (315, "СЗ"),
            (337.5, "С"),
            (360, "С"),
            (None, None),
            (400, "СВ"),  # 400-360=40 → СВ
        ]

        for degrees, expected in test_cases:
            with self.subTest(degrees=degrees):
                result = self.api._get_wind_direction(degrees)
                self.assertEqual(result, expected)

    def test_get_weather_success(self):
        """Тест успешного получения данных о погоде."""
        result = self.api.get_weather("Москва")

        self.assertIsNotNone(result)
        self.assertIsInstance(result, WeatherData)
        self.assertEqual(result.city, "Москва")
        self.assertEqual(result.temperature, 20.0)
        self.assertEqual(result.description, "ясно")
        self.assertEqual(result.humidity, 70)
        self.assertEqual(result.coordinates, (55.7558, 37.6176))

    def test_get_weather_sochi(self):
        """Тест получения погоды для Сочи."""
        result = self.api.get_weather("Сочи")

        self.assertIsNotNone(result)
        self.assertEqual(result.city, "Сочи")
        self.assertEqual(result.temperature, 15.5)
        self.assertEqual(result.description, "преимущественно ясно")
        self.assertEqual(result.coordinates, (43.5855, 39.7231))

    def test_get_weather_other_city(self):
        """Тест получения погоды для другого города."""
        result = self.api.get_weather("Казань")

        self.assertIsNotNone(result)
        self.assertEqual(result.city, "Казань")
        self.assertEqual(result.temperature, 15.5)
        self.assertEqual(result.description, "переменная облачность")
        self.assertEqual(result.coordinates, (55.8304, 49.0661))

    def test_get_weather_invalid_city(self):
        """Тест получения погоды для несуществующего города."""
        with self.assertRaises(ConnectionError) as context:
            self.api.get_weather("НесуществующийГород123")
        self.assertIn("не найден", str(context.exception).lower())

    def test_get_weather_negative_temperature(self):
        """Тест получения погоды с отрицательной температурой."""
        result = self.api.get_weather("мороз")

        self.assertIsNotNone(result)
        self.assertEqual(result.temperature, -15.5)
        self.assertEqual(result.description, "пасмурно")

    def test_get_weather_negative_keyword(self):
        """Тест получения погоды с ключевым словом 'negative'."""
        result = self.api.get_weather("negative test")

        self.assertIsNotNone(result)
        self.assertEqual(result.temperature, -15.5)

    def test_get_weather_wind_direction(self):
        """Тест направления ветра в результатах погоды."""
        result = self.api.get_weather("Москва")

        # Используем правильное имя атрибута
        self.assertEqual(result.wind_direction, "В")

    def test_get_weather_attributes(self):
        """Тест наличия всех необходимых атрибутов в WeatherData."""
        result = self.api.get_weather("Москва")

        # Проверяем наличие основных атрибутов
        self.assertTrue(hasattr(result, 'city'))
        self.assertTrue(hasattr(result, 'temperature'))
        self.assertTrue(hasattr(result, 'description'))
        self.assertTrue(hasattr(result, 'humidity'))
        self.assertTrue(hasattr(result, 'wind_speed'))
        self.assertTrue(hasattr(result, 'wind_direction'))
        self.assertTrue(hasattr(result, 'weather_code'))
        self.assertTrue(hasattr(result, 'coordinates'))

    def test_get_weather_nonexistent_city(self):
        """Тест получения погоды для города, который возвращает None координаты."""
        nonexistent_cities = ["Нью-Йорк", "Токио", "hbe-hopx"]

        for city in nonexistent_cities:
            with self.subTest(city=city):
                with self.assertRaises(ConnectionError) as context:
                    self.api.get_weather(city)
                self.assertIn("не найден", str(context.exception).lower())


class TestWeatherAPIEdgeCases(unittest.TestCase):
    """Тесты граничных случаев для WeatherAPI."""

    def setUp(self):
        """Подготовка перед каждым тестом."""
        self.api = WeatherAPI()

    def test_very_long_city_name(self):
        """Тест очень длинного названия города."""
        long_city = "С" * 1000

        result = self.api.get_city_coordinates(long_city)
        self.assertEqual(result, (55.7558, 37.6176))

    def test_city_name_with_special_chars(self):
        """Тест названия города со специальными символами."""
        special_cities = [
            "москва-сити",
            "ростов-на-дону",
            "нижний новгород",
            "йошкар-ола",
        ]

        for city in special_cities:
            with self.subTest(city=city):
                result = self.api.get_city_coordinates(city)
                self.assertIsNone(result)

    def test_city_name_with_trailing_spaces(self):
        """Тест названия города с пробелами в начале и конце."""
        result = self.api.get_city_coordinates("  москва  ")
        self.assertEqual(result, (55.7558, 37.6176))

    def test_city_with_keywords_returns_coordinates(self):
        """Тест что города с ключевыми словами возвращают координаты."""
        test_cases = [
            "мороз",
            "negative test",
            "city with negative temperature",
            "зимний морозный город",
        ]

        for city in test_cases:
            with self.subTest(city=city):
                result = self.api.get_city_coordinates(city)
                self.assertIsNotNone(result)
                self.assertEqual(result, (55.7558, 37.6176))


class TestWeatherAPIErrorHandling(unittest.TestCase):
    """Тесты обработки ошибок в WeatherAPI."""

    def setUp(self):
        """Подготовка перед каждым тестом."""
        self.api = WeatherAPI()

    def test_connection_error_propagation(self):
        """Тест пробрасывания ConnectionError."""
        with self.assertRaises(ConnectionError) as context:
            self.api.get_weather("несуществующий город")
        self.assertIn("не найден", str(context.exception).lower())


class TestWeatherAPIThemes(unittest.TestCase):
    """Тесты тем (THEMES) в WeatherAPI."""

    def test_themes_attribute(self):
        """Тест наличия атрибута THEMES."""
        api = WeatherAPI()

        self.assertTrue(hasattr(api, 'THEMES'))
        self.assertEqual(api.THEMES, ["default", "dark", "light"])


def run_api_tests():
    """Запуск всех тестов API."""
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    suite.addTests(loader.loadTestsFromTestCase(TestWeatherAPI))
    suite.addTests(loader.loadTestsFromTestCase(TestWeatherAPIErrorHandling))
    suite.addTests(loader.loadTestsFromTestCase(TestWeatherAPIEdgeCases))
    suite.addTests(loader.loadTestsFromTestCase(TestWeatherAPIThemes))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result.wasSuccessful()


if __name__ == '__main__':
    print("🧪 Запуск тестов API модуля...")
    print("=" * 60)

    success = run_api_tests()

    print("=" * 60)
    if success:
        print("✅ Все тесты API прошли успешно!")
    else:
        print("❌ Некоторые тесты API не прошли")

    exit(0 if success else 1)