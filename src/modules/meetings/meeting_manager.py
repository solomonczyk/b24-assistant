from datetime import datetime, timedelta
from typing import List, Dict, Optional
import requests
from config import Config

class MeetingManager:
    def __init__(self):
        self.b24_url = Config.B24_WEBHOOK_URL
        
    async def create_meeting(self, meeting_data: Dict) -> Dict:
        """Создает новую встречу в календаре"""
        try:
            # Создаем событие в календаре
            response = requests.post(f'{self.b24_url}calendar.event.add', json={
                'fields': {
                    'TITLE': meeting_data.get('title', 'Встреча'),
                    'DESCRIPTION': meeting_data.get('description', ''),
                    'DATE_FROM': meeting_data.get('start_time'),
                    'DATE_TO': meeting_data.get('end_time'),
                    'ATTENDEES': meeting_data.get('attendees', []),
                    'LOCATION': meeting_data.get('location', ''),
                    'REMINDER': meeting_data.get('reminder', 15),  # За 15 минут
                    'COLOR': meeting_data.get('color', '#1E88E5')
                }
            })
            
            if response.status_code == 200:
                result = response.json()
                meeting_id = result.get('result')
                
                # Создаем напоминание
                if meeting_data.get('reminder'):
                    await self._create_reminder(meeting_id, meeting_data)
                
                return {'success': True, 'meeting_id': meeting_id}
            else:
                return {'success': False, 'error': 'Ошибка создания встречи'}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    async def get_user_meetings(self, user_id: int, date_from: str = None, date_to: str = None) -> List[Dict]:
        """Получает встречи пользователя за период"""
        try:
            if not date_from:
                date_from = datetime.now().strftime('%Y-%m-%d')
            if not date_to:
                date_to = (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d')
                
            response = requests.get(f'{self.b24_url}calendar.event.get', params={
                'type': 'user',
                'ownerId': user_id,
                'from': date_from,
                'to': date_to
            })
            
            return response.json().get('result', [])
        except Exception as e:
            print(f'Ошибка получения встреч: {e}')
            return []
    
    async def update_meeting(self, meeting_id: int, updates: Dict) -> Dict:
        """Обновляет существующую встречу"""
        try:
            response = requests.post(f'{self.b24_url}calendar.event.update', json={
                'id': meeting_id,
                'fields': updates
            })
            
            if response.status_code == 200:
                return {'success': True}
            else:
                return {'success': False, 'error': 'Ошибка обновления встречи'}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    async def delete_meeting(self, meeting_id: int) -> Dict:
        """Удаляет встречу"""
        try:
            response = requests.post(f'{self.b24_url}calendar.event.delete', json={
                'id': meeting_id
            })
            
            if response.status_code == 200:
                return {'success': True}
            else:
                return {'success': False, 'error': 'Ошибка удаления встречи'}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    async def _create_reminder(self, meeting_id: int, meeting_data: Dict) -> None:
        """Создает напоминание о встрече"""
        try:
            reminder_time = datetime.fromisoformat(meeting_data['start_time']) - timedelta(minutes=meeting_data.get('reminder', 15))
            
            # Здесь можно создать задачу-напоминание
            requests.post(f'{self.b24_url}tasks.task.add', json={
                'fields': {
                    'TITLE': f'Напоминание: {meeting_data.get("title", "Встреча")}',
                    'DESCRIPTION': f'Встреча через {meeting_data.get("reminder", 15)} минут',
                    'RESPONSIBLE_ID': meeting_data.get('responsible_id'),
                    'DEADLINE': reminder_time.isoformat(),
                    'PRIORITY': 'high'
                }
            })
        except Exception as e:
            print(f'Ошибка создания напоминания: {e}')
    
    async def suggest_meeting_time(self, attendees: List[int], duration_minutes: int = 60) -> List[str]:
        """Предлагает оптимальное время для встречи"""
        try:
            # Получаем занятое время всех участников
            busy_times = []
            for attendee_id in attendees:
                meetings = await self.get_user_meetings(attendee_id)
                for meeting in meetings:
                    busy_times.append({
                        'start': meeting.get('DATE_FROM'),
                        'end': meeting.get('DATE_TO')
                    })
            
            # Простая логика поиска свободного времени
            # В реальном проекте здесь будет более сложный алгоритм
            suggested_times = []
            current_time = datetime.now()
            
            for i in range(1, 8):  # Следующие 7 дней
                day_start = current_time.replace(hour=9, minute=0, second=0) + timedelta(days=i)
                
                for hour in [9, 11, 14, 16]:  # Популярные часы для встреч
                    meeting_start = day_start.replace(hour=hour)
                    meeting_end = meeting_start + timedelta(minutes=duration_minutes)
                    
                    # Проверяем, не пересекается ли с занятым временем
                    is_free = True
                    for busy in busy_times:
                        if (meeting_start < busy['end'] and meeting_end > busy['start']):
                            is_free = False
                            break
                    
                    if is_free:
                        suggested_times.append(meeting_start.isoformat())
                        if len(suggested_times) >= 3:  # Максимум 3 предложения
                            break
                            
            return suggested_times
            
        except Exception as e:
            print(f'Ошибка предложения времени: {e}')
            return []
