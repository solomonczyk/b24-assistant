# 🚀 B24 Assistant - Intelligent Business Process Automation for Bitrix24

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com)
[![Bitrix24](https://img.shields.io/badge/Bitrix24-Integration-orange.svg)](https://www.bitrix24.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

**B24 Assistant** - это умный помощник для автоматизации бизнес-процессов в CRM Битрикс24. Система повышает эффективность сотрудников, помогая планировать рабочий день, управлять встречами, календарем и напоминаниями.

![B24 Assistant Demo](demo-screenshot.png)

## ✨ Возможности

### 📋 Планирование рабочего дня
- 🎯 Умная приоритизация задач по важности и срочности
- ⏰ Автоматические планы дня каждое утро в 8:00
- 📊 Анализ загруженности и рекомендации по оптимизации
- 🔍 Поиск свободных блоков времени для работы

### 🤝 Управление встречами
- 📅 Создание встреч с автоматическим поиском оптимального времени
- 👥 Учет календарей всех участников
- ✏️ Редактирование и удаление встреч
- 💡 Предложения по оптимизации расписания

### 📅 Управление календарем
- 🔍 Анализ событий календаря и загруженности
- ⏱️ Поиск свободных слотов для новых встреч
- 📈 Еженедельные обзоры эффективности
- 🎯 Рекомендации по улучшению планирования

### ⏰ Система напоминаний
- 🔔 Умные напоминания с привязкой к задачам и встречам
- 📊 Статистика выполнения напоминаний
- 🔄 Повторяющиеся напоминания
- 📱 Уведомления прямо в интерфейс Битрикс24

### 🔔 Автоматические уведомления
- 🌅 Ежедневные планы в 8:00 утра
- 📊 Еженедельные отчеты по понедельникам
- ⚡ Проактивные напоминания о важных событиях
- 📈 Аналитика эффективности работы

## 🏗️ Технологический стек

**Backend:**
- **Python 3.11+** - основной язык
- **FastAPI** - веб-фреймворк для REST API
- **Uvicorn** - ASGI сервер
- **Pydantic** - валидация данных
- **SQLAlchemy** - ORM для работы с БД

**Интеграции:**
- **Bitrix24 REST API** - основная интеграция с CRM
- **Schedule** - фоновые задачи и уведомления

**Инфраструктура:**
- **Systemd** - управление сервисом в Linux
- **SQLite/PostgreSQL** - база данных
- **Docker** - контейнеризация (опционально)

## 🚀 Быстрый старт

### Требования
- Python 3.11+
- Битрикс24 с настроенным webhook
- Linux сервер (Ubuntu/Debian рекомендуется)

### Установка

1. **Клонирование репозитория:**
```bash
git clone https://github.com/your-username/b24-assistant.git
cd b24-assistant
```

2. **Создание виртуального окружения:**
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate     # Windows
```

3. **Установка зависимостей:**
```bash
pip install -r requirements.txt
```

4. **Настройка конфигурации:**
```bash
cp env_example.txt .env
# Отредактируйте .env файл с вашими настройками Битрикс24
```

5. **Запуск сервера:**
```bash
cd src
python main.py
```

Сервер будет доступен по адресу: `http://localhost:8010`

### 🐳 Docker (альтернативный способ)

```bash
docker build -t b24-assistant .
docker run -p 8010:8010 --env-file .env b24-assistant
```

## 📚 Документация

### API Endpoints

После запуска сервера документация доступна по адресам:
- **Swagger UI:** `http://localhost:8010/docs`
- **ReDoc:** `http://localhost:8010/redoc`

### Основные эндпоинты:

**Системные:**
- `GET /` - Информация о системе
- `GET /health` - Проверка состояния

**Планировщик:**
- `POST /planner/daily-plan` - Генерация плана дня
- `GET /planner/tasks/{user_id}` - Задачи пользователя

**Встречи:**
- `POST /meetings/create` - Создание встречи
- `GET /meetings/user/{user_id}` - Встречи пользователя
- `GET /meetings/suggest-time` - Предложение времени

**Календарь:**
- `GET /calendar/events/{user_id}` - События календаря
- `GET /calendar/free-slots/{user_id}` - Свободные слоты
- `GET /calendar/weekly/{user_id}` - Недельный обзор

**Напоминания:**
- `POST /reminders/create` - Создание напоминания
- `GET /reminders/user/{user_id}` - Напоминания пользователя
- `GET /reminders/statistics/{user_id}` - Статистика

## 🔧 Конфигурация

### Переменные окружения (.env):

```bash
# Битрикс24 настройки
B24_WEBHOOK_URL=https://your-domain.bitrix24.ru/rest/1/your_webhook_code/
B24_USER_ID=1

# Настройки приложения
DEBUG=False
LOG_LEVEL=INFO

# База данных
DATABASE_URL=sqlite:///./b24_assistant.db

# Сервер
APP_HOST=0.0.0.0
APP_PORT=8010
```

### Настройка Битрикс24:

1. Войдите в ваш Битрикс24
2. Перейдите в "Приложения" → "Разработчикам" → "Другое"
3. Создайте входящий вебхук
4. Скопируйте URL вебхука в переменную `B24_WEBHOOK_URL`

## 🚀 Продакшн развертывание

### Systemd сервис (Linux):

```bash
# Копирование в продакшн директорию
sudo cp -r . /opt/b24_assistant/

# Создание systemd сервиса
sudo tee /etc/systemd/system/b24-assistant.service > /dev/null << 'EOF'
[Unit]
Description=B24 Assistant API Server
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/b24_assistant
Environment=PATH=/opt/b24_assistant/venv/bin
ExecStart=/opt/b24_assistant/venv/bin/python src/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Запуск сервиса
sudo systemctl daemon-reload
sudo systemctl enable b24-assistant
sudo systemctl start b24-assistant
```

### Nginx конфигурация:

```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    location /api/ {
        proxy_pass http://localhost:8010/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 🧪 Тестирование

### Тестирование подключения к Битрикс24:
```bash
python test_connection.py
```

### Тестирование API:
```bash
# Проверка здоровья системы
curl http://localhost:8010/health

# Получение задач пользователя
curl http://localhost:8010/planner/tasks/1

# Создание напоминания
curl -X POST "http://localhost:8010/reminders/create" \
-H "Content-Type: application/json" \
-d '{
    "title": "Тестовое напоминание",
    "description": "Проверка API",
    "user_id": 1,
    "reminder_time": "2025-08-22T15:00:00"
}'
```

## 📁 Структура проекта

```
b24_assistant/
├── src/                          # Исходный код
│   ├── main.py                  # Основное приложение FastAPI
│   ├── config.py                # Конфигурация
│   ├── modules/                 # Основные модули
│   │   ├── planner/            # Планировщик дня
│   │   ├── meetings/           # Управление встречами
│   │   ├── calendar/           # Календарь и аналитика
│   │   └── reminders/          # Система напоминаний
│   └── utils/                   # Утилиты
├── tests/                       # Тесты
├── docs/                        # Документация
├── requirements.txt             # Python зависимости
├── test_connection.py           # Тест подключения к Битрикс24
├── demo.html                    # Демо интерфейс
├── deploy.sh                    # Скрипт развертывания
├── Dockerfile                   # Docker конфигурация
├── docker-compose.yml           # Docker Compose
└── README.md                    # Этот файл
```

## 🤝 Вклад в проект

Мы приветствуем вклад в развитие проекта! 

### Как внести свой вклад:

1. Fork репозитория
2. Создайте feature branch (`git checkout -b feature/amazing-feature`)
3. Commit ваши изменения (`git commit -m 'Add amazing feature'`)
4. Push в branch (`git push origin feature/amazing-feature`)
5. Откройте Pull Request

### Правила разработки:

- Следуйте PEP 8 стилю кода Python
- Добавляйте тесты для новых функций
- Обновляйте документацию при необходимости
- Используйте принцип единой ответственности для модулей

## 🐛 Сообщения об ошибках

Если вы нашли ошибку, пожалуйста:

1. Проверьте, что проблема не была уже сообщена в [Issues](https://github.com/your-username/b24-assistant/issues)
2. Создайте новый Issue с детальным описанием
3. Укажите версию Python, операционную систему
4. Приложите логи и скриншоты если возможно

## 📈 Планы развития

- [ ] 🔐 Аутентификация и авторизация пользователей
- [ ] 📱 Мобильное приложение
- [ ] 🤖 Интеграция с ChatGPT для умных рекомендаций
- [ ] 📊 Расширенная аналитика и дашборды
- [ ] 🔄 Интеграция с другими CRM системами
- [ ] 🌍 Мультиязычность интерфейса
- [ ] 📧 Email уведомления
- [ ] 📅 Интеграция с Google Calendar/Outlook

## 📄 Лицензия

Этот проект лицензирован под MIT License - см. файл [LICENSE](LICENSE) для деталей.

## 👥 Команда

- **Лу (AI Assistant)** - Ведущий разработчик и архитектор
- **Andy** - Product Owner и тестировщик

## 🙏 Благодарности

- [FastAPI](https://fastapi.tiangolo.com/) - за отличный веб-фреймворк
- [Bitrix24](https://www.bitrix24.com/) - за мощный CRM и API
- Сообществу Python - за инструменты и библиотеки
- Всем контрибьюторам проекта

## 📞 Поддержка

- 📧 Email: support@b24-assistant.com
- 💬 Telegram: @b24_assistant_support
- 📖 Wiki: [GitHub Wiki](https://github.com/your-username/b24-assistant/wiki)
- 🎥 YouTube: [Видео-инструкции](https://youtube.com/b24assistant)

---

⭐ **Если проект был полезен, поставьте звездочку!** ⭐

![Made with ❤️ by AI Assistant](https://img.shields.io/badge/Made%20with-❤️-red.svg)