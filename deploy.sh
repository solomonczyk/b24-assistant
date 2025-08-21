#!/bin/bash

# B24 Assistant - Скрипт развертывания на продакшн сервере
# Автор: Лу (AI Assistant)

echo "🚀 Развертывание B24 Assistant на продакшн сервере"
echo "=================================================="

# Конфигурация
PROJECT_NAME="b24_assistant"
PROJECT_DIR="/opt/$PROJECT_NAME"
SERVICE_NAME="b24-assistant"
PYTHON_VERSION="3.11"

# Определяем свободный порт (начиная с 8010)
echo "🔍 Поиск свободного порта..."
PORT=8010
while netstat -tuln | grep -q ":$PORT "; do
    PORT=$((PORT + 1))
done
echo "✅ Найден свободный порт: $PORT"

# Создаем директорию проекта
echo "📁 Создание директории проекта..."
sudo mkdir -p $PROJECT_DIR
sudo chown $USER:$USER $PROJECT_DIR

# Распаковываем архив
echo "📦 Распаковка проекта..."
tar -xzf b24_assistant.tar.gz -C $PROJECT_DIR

# Переходим в директорию проекта
cd $PROJECT_DIR

# Устанавливаем Python и зависимости
echo "🐍 Установка Python и зависимостей..."
sudo apt update
sudo apt install -y python3 python3-pip python3-venv

# Создаем виртуальное окружение
echo "🔧 Создание виртуального окружения..."
python3 -m venv venv
source venv/bin/activate

# Устанавливаем зависимости
echo "📚 Установка зависимостей..."
pip install --upgrade pip
pip install -r requirements.txt

# Создаем .env файл
echo "⚙️ Создание конфигурации..."
cat > .env << EOF
# Битрикс24 настройки
B24_WEBHOOK_URL=https://b24-ojmx16.bitrix24.ru/rest/1/uc51ezofwxjffoib/
B24_USER_ID=1

# Настройки приложения
DEBUG=False
LOG_LEVEL=INFO

# База данных
DATABASE_URL=sqlite:///./b24_assistant.db

# Сервер
APP_HOST=0.0.0.0
APP_PORT=$PORT
EOF

# Обновляем порт в main.py
echo "🔧 Обновление порта в коде..."
sed -i "s/port=800[0-9]/port=$PORT/g" src/main.py

# Создаем systemd service
echo "🛠️ Создание systemd service..."
sudo tee /etc/systemd/system/$SERVICE_NAME.service > /dev/null << EOF
[Unit]
Description=B24 Assistant API Server
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$PROJECT_DIR
Environment=PATH=$PROJECT_DIR/venv/bin
ExecStart=$PROJECT_DIR/venv/bin/python src/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Создаем директории для логов
sudo mkdir -p /var/log/$SERVICE_NAME
sudo chown $USER:$USER /var/log/$SERVICE_NAME

# Запускаем сервис
echo "🚀 Запуск сервиса..."
sudo systemctl daemon-reload
sudo systemctl enable $SERVICE_NAME
sudo systemctl start $SERVICE_NAME

# Проверяем статус
echo "📊 Проверка статуса сервиса..."
sleep 3
sudo systemctl status $SERVICE_NAME --no-pager

# Проверяем доступность API
echo "🌐 Проверка API..."
sleep 2
curl -s http://localhost:$PORT/ | python3 -m json.tool || echo "API пока недоступен"

# Настройка Nginx (если установлен)
if command -v nginx &> /dev/null; then
    echo "🌍 Настройка Nginx..."
    sudo tee /etc/nginx/sites-available/$SERVICE_NAME > /dev/null << EOF
server {
    listen 80;
    server_name _;
    
    location /$PROJECT_NAME/ {
        proxy_pass http://localhost:$PORT/;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF
    
    sudo ln -sf /etc/nginx/sites-available/$SERVICE_NAME /etc/nginx/sites-enabled/
    sudo nginx -t && sudo systemctl reload nginx
fi

echo "=================================================="
echo "✅ Развертывание завершено!"
echo "🌐 API доступен по адресу: http://your-server:$PORT"
echo "📚 Документация: http://your-server:$PORT/docs"
echo "🔧 Управление сервисом:"
echo "   sudo systemctl start $SERVICE_NAME"
echo "   sudo systemctl stop $SERVICE_NAME" 
echo "   sudo systemctl restart $SERVICE_NAME"
echo "   sudo systemctl status $SERVICE_NAME"
echo "📋 Логи: sudo journalctl -u $SERVICE_NAME -f"
echo "=================================================="

