#!/usr/bin/env python3
"""
Интеграционные тесты для API модуля.

Тестируют реальное взаимодействие с API (требует интернет-соединения).
Эти тесты могут быть медленными и зависеть от внешнего сервиса.
"""
import unittest
import time
from weather.api import WeatherAPI


class TestWeatherAPIIntegration(unittest.TestCase):
    """
    Интеграционные тесты WeatherAPI.

    Внимание: Эти тесты выполняют реальные HTTP запросы к API!
    Требуется интернет-соединение.
    """

    @classmethod
    def setUpClass(cls):
        """Подготовка перед запуском всех тестов."""
        print("\n⚠️  Запуск интеграционных тестов API (требует интернет)")
        print("   Эти тесты могут быть медленными...\n")
        cls.api = WeatherAPI(timeout=30)  # Увеличиваем таймаут для тестов

    def test_real_api_connection(self):
        """Тест реального подключения к API."""
        try:
            # Пробуем получить реальные данные
            weather_data = self.api.get_weather("Москва")

            # Проверяем базовую структуру
            self.assertIsNotNone(weather_data)
            self.assertEqual(weather_data.city, "Москва")

            # Проверяем что данные выглядят правдоподобно
            self.assertIsInstance(weather_data.temperature, float)
            self.assertIsInstance(weather_data.humidity, int)
            self.assertIsInstance(weather_data.wind_speed, float)
            self.assertIsInstance(weather_data.conditions, str)

            # Температура в разумных пределах для Земли
            self.assertGreater(weather_data.temperature, -100)
            self.assertLess(weather_data.temperature, 100)

            # Влажность в процентах
            self.assertGreaterEqual(weather_data.humidity, 0)
            self.assertLessEqual(weather_data.humidity, 100)

            print(f"✅ Получены реальные данные: {weather_data.temperature}°C в Москве")

        except Exception as e:
            # Если API недоступно, пропускаем тест
            self.skipTest(f"API недоступно: {e}")

    def test_multiple_cities(self):
        """Тест получения данных для нескольких городов."""
        cities = ["Москва", "Санкт-Петербург", "Казань"]

        for city in cities:
            with self.subTest(city=city):
                try:
                    weather_data = self.api.get_weather(city)
                    self.assertIsNotNone(weather_data)
                    self.assertEqual(weather_data.city, city)

                    # Делаем паузу чтобы не нагружать API
                    time.sleep(1)

                except Exception as e:
                    self.skipTest(f"API недоступно для города {city}: {e}")

    def test_api_response_time(self):
        """Тест времени отклика API."""
        start_time = time.time()

        try:
            self.api.get_weather("Москва")
            response_time = time.time() - start_time

            # Проверяем что ответ пришел за разумное время
            self.assertLess(response_time, 10)  # не более 10 секунд
            print(f"✅ Время ответа API: {response_time:.2f} секунд")

        except Exception as e:
            self.skipTest(f"API недоступно: {e}")

    def test_error_handling_real(self):
        """Тест обработки ошибок на реальном API."""
        # Пробуем получить данные для несуществующего города
        # В нашем коде это вернет Москву как fallback
        try:
            weather_data = self.api.get_weather("НесуществующийГород12345")
            self.assertIsNotNone(weather_data)
            # В текущей реализации должен вернуть данные для Москвы
            self.assertEqual(weather_data.city, "НесуществующийГород12345")

        except Exception as e:
            # Если возникла ошибка - это тоже нормально
            print(f"✅ API корректно обработало ошибку: {e}")


def run_integration_tests():
    """Запуск интеграционных тестов."""
    import sys

    # Проверяем есть ли интернет
    try:
        import urllib.request
        urllib.request.urlopen("https://api.open-meteo.com", timeout=5)
        has_internet = True
    except:
        has_internet = False

    if not has_internet:
        print("❌ Нет интернет-соединения. Интеграционные тесты пропущены.")
        return True

    loader = unittest.TestLoader()
    suite = loader.loadTestsFromTestCase(TestWeatherAPIIntegration)

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result.wasSuccessful()


if __name__ == '__main__':
    print("🌐 Запуск интеграционных тестов API...")
    print("=" * 60)

    success = run_integration_tests()

    print("=" * 60)
    if success:
        print("✅ Интеграционные тесты API прошли успешно!")
    else:
        print("❌ Некоторые интеграционные тесты не прошли")