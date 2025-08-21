#!/usr/bin/env python3
"""
Тестовый скрипт для проверки работы B24 Assistant
"""

import asyncio
import requests
import json
from datetime import datetime, timedelta

# URL API
BASE_URL = "http://localhost:8000"

def test_health_check():
    """Тест проверки здоровья API"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"✅ Health check: {response.status_code}")
        print(f"   Response: {response.json()}")
        return True
    except Exception as e:
        print(f" Health check failed: {e}")
        return False

def test_root_endpoint():
    """Тест корневого endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f" Root endpoint: {response.status_code}")
        print(f"   Response: {response.json()}")
        return True
    except Exception as e:
        print(f" Root endpoint failed: {e}")
        return False

def test_planner_endpoints():
    """Тест endpoints планировщика"""
    try:
        # Тест получения плана на день
        test_user_id = 1
        response = requests.post(f"{BASE_URL}/planner/daily-plan", 
                               json={"user_id": test_user_id})
        print(f" Daily plan endpoint: {response.status_code}")
        
        # Тест получения задач
        response = requests.get(f"{BASE_URL}/planner/tasks/{test_user_id}")
        print(f" Tasks endpoint: {response.status_code}")
        
        return True
    except Exception as e:
        print(f" Planner endpoints failed: {e}")
        return False

def test_meeting_endpoints():
    """Тест endpoints встреч"""
    try:
        # Тест создания встречи
        meeting_data = {
            "title": "Тестовая встреча",
            "description": "Встреча для тестирования API",
            "start_time": (datetime.now() + timedelta(hours=1)).isoformat(),
            "end_time": (datetime.now() + timedelta(hours=2)).isoformat(),
            "attendees": [1],
            "location": "Онлайн",
            "reminder": 15
        }
        
        response = requests.post(f"{BASE_URL}/meetings/create", json=meeting_data)
        print(f" Create meeting endpoint: {response.status_code}")
        
        return True
    except Exception as e:
        print(f" Meeting endpoints failed: {e}")
        return False

def test_calendar_endpoints():
    """Тест endpoints календаря"""
    try:
        test_user_id = 1
        
        # Тест получения событий
        response = requests.get(f"{BASE_URL}/calendar/events/{test_user_id}")
        print(f" Calendar events endpoint: {response.status_code}")
        
        # Тест оптимизации расписания
        response = requests.get(f"{BASE_URL}/calendar/optimize/{test_user_id}")
        print(f" Calendar optimize endpoint: {response.status_code}")
        
        return True
    except Exception as e:
        print(f" Calendar endpoints failed: {e}")
        return False

def test_reminder_endpoints():
    """Тест endpoints напоминаний"""
    try:
        test_user_id = 1
        
        # Тест получения напоминаний
        response = requests.get(f"{BASE_URL}/reminders/user/{test_user_id}")
        print(f" User reminders endpoint: {response.status_code}")
        
        # Тест статистики
        response = requests.get(f"{BASE_URL}/reminders/statistics/{test_user_id}")
        print(f" Reminders statistics endpoint: {response.status_code}")
        
        return True
    except Exception as e:
        print(f" Reminder endpoints failed: {e}")
        return False

def run_all_tests():
    """Запуск всех тестов"""
    print(" Запуск тестов B24 Assistant API")
    print("=" * 50)
    
    tests = [
        ("Health Check", test_health_check),
        ("Root Endpoint", test_root_endpoint),
        ("Planner Endpoints", test_planner_endpoints),
        ("Meeting Endpoints", test_meeting_endpoints),
        ("Calendar Endpoints", test_calendar_endpoints),
        ("Reminder Endpoints", test_reminder_endpoints)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n Тестирую: {test_name}")
        print("-" * 30)
        
        if test_func():
            passed += 1
            print(f" {test_name}: PASSED")
        else:
            print(f" {test_name}: FAILED")
    
    print("\n" + "=" * 50)
    print(f" Результаты тестирования: {passed}/{total} тестов пройдено")
    
    if passed == total:
        print(" Все тесты пройдены успешно!")
    else:
        print("  Некоторые тесты не пройдены")
    
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    exit(0 if success else 1)
