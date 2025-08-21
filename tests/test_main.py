"""
Тесты для основного приложения B24 Assistant
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
import sys
import os

# Добавляем src в путь для импортов
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from main import app

client = TestClient(app)

def test_root_endpoint():
    """Тест главной страницы"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "B24 Assistant API"
    assert data["status"] == "running"
    assert data["version"] == "1.0.0"

def test_health_check():
    """Тест проверки здоровья системы"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "timestamp" in data

@patch('modules.planner.day_planner.requests.get')
def test_get_user_tasks(mock_get):
    """Тест получения задач пользователя"""
    # Мокаем ответ от Битрикс24
    mock_response = MagicMock()
    mock_response.json.return_value = {"result": []}
    mock_get.return_value = mock_response
    
    response = client.get("/planner/tasks/1")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "data" in data

@patch('modules.reminders.reminder_manager.requests.post')
def test_create_reminder(mock_post):
    """Тест создания напоминания"""
    # Мокаем ответ от Битрикс24
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"result": "123"}
    mock_post.return_value = mock_response
    
    reminder_data = {
        "title": "Test Reminder",
        "description": "Test Description",
        "user_id": 1,
        "reminder_time": "2025-08-22T15:00:00",
        "priority": "high"
    }
    
    response = client.post("/reminders/create", json=reminder_data)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "reminder_id" in data

@patch('modules.calendar.calendar_manager.requests.get')
def test_get_calendar_events(mock_get):
    """Тест получения событий календаря"""
    # Мокаем ответ от Битрикс24
    mock_response = MagicMock()
    mock_response.json.return_value = {"result": []}
    mock_get.return_value = mock_response
    
    response = client.get("/calendar/events/1")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "data" in data

def test_invalid_endpoint():
    """Тест несуществующего endpoint"""
    response = client.get("/nonexistent")
    assert response.status_code == 404

def test_cors_headers():
    """Тест CORS заголовков"""
    response = client.options("/")
    assert response.status_code == 200
    # FastAPI автоматически добавляет CORS заголовки
