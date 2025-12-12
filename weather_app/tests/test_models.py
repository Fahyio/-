import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from weather.models import WeatherData
import unittest


class TestWeatherData(unittest.TestCase):
    def test_weather_data_creation(self):
        """Тест создания объекта WeatherData."""
        data = WeatherData(
            city="Москва",
            temperature=20.0,
            description="ясно",
            humidity=65,
            wind_speed=5.0,
            wind_direction="С",
            weather_code=0,
            coordinates=(55.7558, 37.6176)
        )
        self.assertEqual(data.city, "Москва")
        self.assertEqual(data.temperature, 20.0)
        self.assertEqual(data.description, "ясно")
        self.assertEqual(data.humidity, 65)
        self.assertEqual(data.wind_speed, 5.0)
        self.assertEqual(data.wind_direction, "С")
        self.assertEqual(data.weather_code, 0)
        self.assertEqual(data.coordinates, (55.7558, 37.6176))
        print("✓ test_weather_data_creation passed")

    def test_to_dict_method(self):
        """Тест метода to_dict."""
        data = WeatherData(
            city="Москва",
            temperature=20.0,
            description="ясно",
            humidity=65
        )
        result = data.to_dict()
        self.assertIsInstance(result, dict)
        self.assertEqual(result['город'], "Москва")
        self.assertEqual(result['температура'], 20.0)
        self.assertEqual(result['описание'], "ясно")
        self.assertEqual(result['влажность'], 65)

    def test_from_dict_method(self):
        """Тест метода from_dict."""
        test_dict = {
            'город': 'Москва',
            'температура': 20.0,
            'описание': 'ясно',
            'влажность': 65,
            'скорость_ветра': 5.0,
            'направление_ветра': 'С'
        }

        data = WeatherData.from_dict(test_dict)
        self.assertEqual(data.city, "Москва")
        self.assertEqual(data.temperature, 20.0)
        self.assertEqual(data.description, "ясно")
        self.assertEqual(data.humidity, 65)
        self.assertEqual(data.wind_speed, 5.0)
        self.assertEqual(data.wind_direction, "С")

    def test_repr_method(self):
        """Тест метода __repr__."""
        data = WeatherData(
            city="Москва",
            temperature=20.0,
            description="ясно"
        )
        repr_str = repr(data)
        self.assertIn("Москва", repr_str)
        self.assertIn("20.0", repr_str)
        self.assertIn("ясно", repr_str)


if __name__ == '__main__':
    unittest.main()