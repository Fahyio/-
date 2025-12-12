"""
Пакет тестов для проекта "Погода".

Содержит модульные и интеграционные тесты для всех компонентов приложения.
"""

__version__ = "1.0.0"
__author__ = "Weather App Testing"

# Экспортируем основные тестовые функции
from .test_api import run_api_tests
from .test_api_integration import run_integration_tests

__all__ = ['run_api_tests', 'run_integration_tests']