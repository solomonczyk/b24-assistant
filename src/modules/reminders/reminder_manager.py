from datetime import datetime, timedelta
from typing import List, Dict, Optional
import requests
import asyncio
from config import Config

class ReminderManager:
    def __init__(self):
        self.b24_url = Config.B24_WEBHOOK_URL
        self.active_reminders = {}
        
    async def create_reminder(self, reminder_data: Dict) -> Dict:
        """Создает новое напоминание"""
        try:
            # Создаем задачу-напоминание
            response = requests.post(f'{self.b24_url}tasks.task.add', json={
                'fields': {
                    'TITLE': reminder_data.get('title', 'Напоминание'),
                    'DESCRIPTION': reminder_data.get('description', ''),
                    'RESPONSIBLE_ID': reminder_data.get('user_id'),
                    'DEADLINE': reminder_data.get('reminder_time'),
                    'PRIORITY': reminder_data.get('priority', 'normal'),
                    'UF_CRM_TASK': reminder_data.get('related_entity', ''),
                    'UF_CRM_TASK_TYPE': reminder_data.get('reminder_type', 'general')
                }
            })
            
            if response.status_code == 200:
                result = response.json()
                reminder_id = result.get('result')
                
                # Сохраняем в активные напоминания
                self.active_reminders[reminder_id] = {
                    'id': reminder_id,
                    'user_id': reminder_data.get('user_id'),
                    'title': reminder_data.get('title'),
                    'reminder_time': reminder_data.get('reminder_time'),
                    'type': reminder_data.get('reminder_type', 'general'),
                    'status': 'active'
                }
                
                return {'success': True, 'reminder_id': reminder_id}
            else:
                return {'success': False, 'error': 'Ошибка создания напоминания'}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    async def create_smart_reminder(self, user_id: int, entity_type: str, entity_id: int, 
                                  reminder_type: str = 'deadline') -> Dict:
        """Создает умное напоминание на основе типа сущности"""
        try:
            reminder_configs = {
                'task': {
                    'title': 'Напоминание о задаче',
                    'description': 'Проверьте статус и прогресс выполнения',
                    'priority': 'normal'
                },
                'meeting': {
                    'title': 'Подготовка к встрече',
                    'description': 'Подготовьте материалы и план встречи',
                    'priority': 'high'
                },
                'deal': {
                    'title': 'Напоминание о сделке',
                    'description': 'Проверьте этап и необходимые действия',
                    'priority': 'high'
                },
                'contact': {
                    'title': 'Напоминание о контакте',
                    'description': 'Планируйте следующий контакт',
                    'priority': 'normal'
                }
            }
            
            config = reminder_configs.get(entity_type, reminder_configs['task'])
            
            # Определяем время напоминания
            reminder_time = await self._calculate_reminder_time(entity_type, entity_id, reminder_type)
            
            reminder_data = {
                'user_id': user_id,
                'title': config['title'],
                'description': config['description'],
                'reminder_time': reminder_time,
                'priority': config['priority'],
                'related_entity': f'{entity_type}_{entity_id}',
                'reminder_type': reminder_type
            }
            
            return await self.create_reminder(reminder_data)
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    async def _calculate_reminder_time(self, entity_type: str, entity_id: int, reminder_type: str) -> str:
        """Вычисляет оптимальное время для напоминания"""
        try:
            if reminder_type == 'deadline':
                # Получаем дедлайн сущности
                if entity_type == 'task':
                    response = requests.get(f'{self.b24_url}tasks.task.get', params={'taskId': entity_id})
                    if response.status_code == 200:
                        task_data = response.json().get('result', {})
                        deadline = task_data.get('DEADLINE')
                        if deadline:
                            # Напоминание за 1 день
                            reminder_time = datetime.fromisoformat(deadline) - timedelta(days=1)
                            return reminder_time.isoformat()
                
                elif entity_type == 'meeting':
                    response = requests.get(f'{self.b24_url}calendar.event.get', params={'id': entity_id})
                    if response.status_code == 200:
                        meeting_data = response.json().get('result', {})
                        start_time = meeting_data.get('DATE_FROM')
                        if start_time:
                            # Напоминание за 15 минут
                            reminder_time = datetime.fromisoformat(start_time) - timedelta(minutes=15)
                            return reminder_time.isoformat()
            
            # По умолчанию - через 1 час
            return (datetime.now() + timedelta(hours=1)).isoformat()
            
        except Exception as e:
            print(f'Ошибка вычисления времени напоминания: {e}')
            return (datetime.now() + timedelta(hours=1)).isoformat()
    
    async def get_user_reminders(self, user_id: int, status: str = 'active') -> List[Dict]:
        """Получает напоминания пользователя"""
        try:
            response = requests.get(f'{self.b24_url}tasks.task.list', params={
                'filter[RESPONSIBLE_ID]': user_id,
                'filter[TITLE]': '%Напоминание%',
                'filter[STATUS]': [1, 2, 3] if status == 'active' else [4, 5, 6]
            })
            
            reminders = response.json().get('result', [])
            
            # Фильтруем только напоминания
            filtered_reminders = []
            for reminder in reminders:
                if 'UF_CRM_TASK_TYPE' in reminder and reminder['UF_CRM_TASK_TYPE']:
                    filtered_reminders.append({
                        'id': reminder['ID'],
                        'title': reminder['TITLE'],
                        'description': reminder['DESCRIPTION'],
                        'deadline': reminder['DEADLINE'],
                        'priority': reminder['PRIORITY'],
                        'status': reminder['STATUS'],
                        'type': reminder.get('UF_CRM_TASK_TYPE', 'general'),
                        'related_entity': reminder.get('UF_CRM_TASK', '')
                    })
            
            return filtered_reminders
            
        except Exception as e:
            print(f'Ошибка получения напоминаний: {e}')
            return []
    
    async def mark_reminder_completed(self, reminder_id: int) -> Dict:
        """Отмечает напоминание как выполненное"""
        try:
            response = requests.post(f'{self.b24_url}tasks.task.update', json={
                'taskId': reminder_id,
                'fields': {
                    'STATUS': 5  # Завершено
                }
            })
            
            if response.status_code == 200:
                # Убираем из активных
                if reminder_id in self.active_reminders:
                    del self.active_reminders[reminder_id]
                
                return {'success': True}
            else:
                return {'success': False, 'error': 'Ошибка обновления напоминания'}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    async def create_recurring_reminder(self, reminder_data: Dict, recurrence: str) -> Dict:
        """Создает повторяющееся напоминание"""
        try:
            base_time = datetime.fromisoformat(reminder_data['reminder_time'])
            
            if recurrence == 'daily':
                interval = timedelta(days=1)
            elif recurrence == 'weekly':
                interval = timedelta(weeks=1)
            elif recurrence == 'monthly':
                interval = timedelta(days=30)
            else:
                return {'success': False, 'error': 'Неподдерживаемый тип повторения'}
            
            # Создаем серию напоминаний
            created_reminders = []
            for i in range(5):  # Создаем на 5 периодов вперед
                reminder_time = base_time + (interval * i)
                
                if reminder_time > datetime.now():
                    reminder_data_copy = reminder_data.copy()
                    reminder_data_copy['reminder_time'] = reminder_time.isoformat()
                    
                    result = await self.create_reminder(reminder_data_copy)
                    if result['success']:
                        created_reminders.append(result['reminder_id'])
            
            return {
                'success': True,
                'created_count': len(created_reminders),
                'reminder_ids': created_reminders
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    async def get_reminder_statistics(self, user_id: int, period_days: int = 30) -> Dict:
        """Получает статистику по напоминаниям"""
        try:
            start_date = (datetime.now() - timedelta(days=period_days)).strftime('%Y-%m-%d')
            
            all_reminders = await self.get_user_reminders(user_id, 'all')
            
            # Фильтруем по периоду
            period_reminders = [
                r for r in all_reminders 
                if r['deadline'] and r['deadline'] >= start_date
            ]
            
            # Статистика
            total_reminders = len(period_reminders)
            completed_reminders = len([r for r in period_reminders if r['status'] in [4, 5]])
            overdue_reminders = len([r for r in period_reminders if r['deadline'] < datetime.now().isoformat() and r['status'] not in [4, 5]])
            
            completion_rate = (completed_reminders / total_reminders * 100) if total_reminders > 0 else 0
            
            return {
                'period_days': period_days,
                'total_reminders': total_reminders,
                'completed_reminders': completed_reminders,
                'overdue_reminders': overdue_reminders,
                'completion_rate': round(completion_rate, 1),
                'active_reminders': len(self.active_reminders)
            }
            
        except Exception as e:
            print(f'Ошибка получения статистики: {e}')
            return {}
