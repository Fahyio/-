#!/bin/bash
echo "🌤️  ПРОЕКТ 'ПОГОДА' - ПАНЕЛЬ УПРАВЛЕНИЯ"
echo "========================================"

echo "📍 Текущая директория: $(pwd)"

echo ""
echo "🚀 Выберите действие:"
echo " 1) Получить погоду для Москвы"
echo " 2) Получить погоду для другого города"
echo " 3) Открыть документацию"
echo " 4) Запустить тесты"
echo " 5) Очистить кэш"
echo " 6) Показать структуру проекта"
echo " h) Помощь (все команды)"
echo " q) Выйти"

read -p "Ваш выбор (1-6,h,q): " choice

case $choice in
    1)
        echo "🌡️  Получение погоды для Москвы..."
        python main.py --city "Москва"
        ;;
    2)
        read -p "Введите город: " city
        read -p "Формат (short/detailed) [short]: " format
        format=${format:-short}
        echo "🌡️  Получение погоды для $city..."
        python main.py --city "$city" --format "$format"
        ;;
    3)
        echo "📚 Открываю документацию..."
        if [ -f "docs/build/html/index.html" ]; then
            open docs/build/html/index.html
        else
            echo "Документация не собрана. Собираю..."
            (cd docs && make html 2>/dev/null && open build/html/index.html)
        fi
        ;;
    4)
        echo "🧪 Запуск тестов..."
        if [ -d "tests" ] && [ -f "tests/__init__.py" ]; then
            python -m pytest tests/ -v
        else
            echo "Тесты не найдены."
            echo "Создайте тесты в директории tests/"
        fi
        ;;
    5)
        echo "🗑️  Очистка кэша..."
        python main.py --clear-cache
        ;;
    6)
        echo "📁 Структура проекта:"
        echo ""
        echo "Корень проекта ($(pwd)):"
        ls -la | grep -E "main.py|requirements|README|\.sh$"
        echo ""
        echo "Пакет weather/:"
        ls -la weather/
        echo ""
        echo "Документация docs/:"
        ls -la docs/
        ;;
    h|H)
        echo "📖 СПИСОК КОМАНД:"
        echo ""
        echo "🌤️  ПОЛУЧЕНИЕ ПОГОДЫ:"
        echo "  python main.py --city 'Москва'"
        echo "  python main.py --city 'Санкт-Петербург' --format detailed"
        echo "  python main.py --city 'Казань' --force"
        echo "  python main.py --clear-cache"
        echo "  python main.py --help"
        echo ""
        echo "📚 ДОКУМЕНТАЦИЯ:"
        echo "  open docs/build/html/index.html"
        echo "  cd docs && make html"
        echo ""
        echo "🧪 ТЕСТЫ:"
        echo "  python -m pytest tests/ -v"
        echo "  mkdir -p tests && touch tests/__init__.py"
        ;;
    q|Q)
        echo "👋 Выход"
        ;;
    *)
        echo "❌ Неверный выбор"
        ;;
esac
