#!/usr/bin/env python3
"""
Тестовый скрипт для проверки подключения к Битрикс24
"""
import requests
import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

def test_b24_connection():
    """Тестирует подключение к Битрикс24"""
    
    webhook_url = os.getenv('B24_WEBHOOK_URL', 'https://b24-ojmx16.bitrix24.ru/rest/1/uc51ezofwxjffoib/')
    
    if not webhook_url or webhook_url == 'https://your-domain.bitrix24.ru/rest/1/your_webhook_code/':
        print("❌ ОШИБКА: Не настроен B24_WEBHOOK_URL в .env файле")
        print("Создайте .env файл по примеру env_example.txt")
        return False
    
    print(f"🔗 Тестируем подключение к: {webhook_url}")
    
    # Тест 1: Проверка базового подключения
    try:
        response = requests.get(f'{webhook_url}profile', timeout=10)
        print(f"📡 Статус подключения: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Подключение к Битрикс24 успешно!")
            print(f"👤 Пользователь: {data.get('result', {}).get('NAME', 'Неизвестно')}")
            return True
        else:
            print(f"❌ Ошибка подключения: {response.status_code}")
            print(f"Ответ: {response.text[:200]}...")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Ошибка сети: {e}")
        return False

def test_api_methods():
    """Тестирует основные API методы"""
    
    webhook_url = os.getenv('B24_WEBHOOK_URL', 'https://b24-ojmx16.bitrix24.ru/rest/1/uc51ezofwxjffoib/')
    
    methods_to_test = [
        ('tasks.task.list', 'Получение списка задач'),
        ('calendar.event.get', 'Получение событий календаря'),
        ('user.current', 'Получение текущего пользователя')
    ]
    
    print("\n🧪 Тестируем API методы:")
    
    for method, description in methods_to_test:
        try:
            response = requests.get(f'{webhook_url}{method}', timeout=5)
            
            if response.status_code == 200:
                print(f"✅ {method}: {description} - OK")
            else:
                print(f"⚠️ {method}: {description} - Статус {response.status_code}")
                
        except Exception as e:
            print(f"❌ {method}: {description} - Ошибка: {e}")

if __name__ == "__main__":
    print("🚀 B24 Assistant - Тест подключения")
    print("=" * 50)
    
    # Основной тест подключения
    if test_b24_connection():
        # Если основной тест прошел, тестируем API методы
        test_api_methods()
    
    print("\n" + "=" * 50)
    print("Для запуска сервера используйте: python src/main.py")
