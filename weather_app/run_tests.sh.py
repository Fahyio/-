#!/bin/bash
echo "🧪 ЗАПУСК ТЕСТОВ ПРОЕКТА 'ПОГОДА'"
echo "=========================================="

# Создаем виртуальное окружение если нужно
if [ ! -d "venv" ]; then
    echo "Создание виртуального окружения..."
    python3 -m venv venv
fi

# Активируем виртуальное окружение
source venv/bin/activate

# Устанавливаем зависимости
echo "Установка зависимостей..."
pip install -r requirements.txt > /dev/null 2>&1

# Устанавливаем дополнительные зависимости для тестов
echo "Установка тестовых зависимостей..."
pip install requests-mock > /dev/null 2>&1

echo ""
echo "🔧 Запуск модульных тестов API..."
python -m pytest tests/test_api.py -v

echo ""
echo "🌐 Запуск интеграционных тестов API (требует интернет)..."
python -m pytest tests/test_api_integration.py -v

echo ""
echo "📊 Запуск всех тестов вместе..."
python -m pytest tests/ -v

echo ""
echo "=========================================="
echo "✅ Тестирование завершено!"