from datetime import datetime, timedelta
from typing import List, Dict, Optional
import requests
from config import Config

class DayPlanner:
    def __init__(self):
        self.b24_url = Config.B24_WEBHOOK_URL
        
    async def get_today_tasks(self, user_id: int) -> List[Dict]:
        """Получает задачи на сегодня для пользователя"""
        try:
            response = requests.get(f'{self.b24_url}tasks.task.list', params={
                'filter[RESPONSIBLE_ID]': user_id,
                'filter[STATUS]': [1, 2, 3],  # Активные статусы
                'filter[DEADLINE]': datetime.now().strftime('%Y-%m-%d')
            })
            return response.json().get('result', [])
        except Exception as e:
            print(f'Ошибка получения задач: {e}')
            return []
    
    async def prioritize_tasks(self, tasks: List[Dict]) -> List[Dict]:
        """Приоритизирует задачи по важности и срочности"""
        for task in tasks:
            # Простая логика приоритизации
            priority = 0
            if task.get('priority') == 'high':
                priority += 3
            if task.get('deadline'):
                deadline = datetime.fromisoformat(task['deadline'])
                days_left = (deadline - datetime.now()).days
                if days_left <= 1:
                    priority += 2
                elif days_left <= 3:
                    priority += 1
            task['calculated_priority'] = priority
        
        return sorted(tasks, key=lambda x: x['calculated_priority'], reverse=True)
    
    async def generate_daily_plan(self, user_id: int) -> Dict:
        """Генерирует план на день"""
        tasks = await self.get_today_tasks(user_id)
        prioritized_tasks = await self.prioritize_tasks(tasks)
        
        # Получаем информацию о встречах на сегодня
        meetings_info = await self._get_meetings_info(user_id)
        
        # Рассчитываем свободное время
        free_time_blocks = await self._calculate_free_time(user_id)
        
        return {
            'date': datetime.now().strftime('%Y-%m-%d'),
            'total_tasks': len(tasks),
            'high_priority': len([t for t in prioritized_tasks if t.get('calculated_priority', 0) >= 3]),
            'tasks': prioritized_tasks[:10],  # Топ-10 задач
            'meetings': meetings_info,
            'free_time_blocks': free_time_blocks,
            'recommendations': self._generate_recommendations(prioritized_tasks, meetings_info)
        }
    
    async def _get_meetings_info(self, user_id: int) -> Dict:
        """Получает информацию о встречах на сегодня"""
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            response = requests.get(f'{self.b24_url}calendar.event.get', params={
                'type': 'user',
                'ownerId': user_id,
                'from': today,
                'to': today
            })
            
            meetings = response.json().get('result', [])
            total_meeting_time = 0
            
            for meeting in meetings:
                if meeting.get('DATE_FROM') and meeting.get('DATE_TO'):
                    start = datetime.fromisoformat(meeting['DATE_FROM'])
                    end = datetime.fromisoformat(meeting['DATE_TO'])
                    duration = (end - start).total_seconds() / 3600  # в часах
                    total_meeting_time += duration
            
            return {
                'total_meetings': len(meetings),
                'total_hours': round(total_meeting_time, 2),
                'meetings': meetings[:5]  # Показываем только первые 5
            }
        except Exception as e:
            print(f'Ошибка получения встреч: {e}')
            return {'total_meetings': 0, 'total_hours': 0, 'meetings': []}
    
    async def _calculate_free_time(self, user_id: int) -> List[Dict]:
        """Рассчитывает свободные блоки времени"""
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            response = requests.get(f'{self.b24_url}calendar.event.get', params={
                'type': 'user',
                'ownerId': user_id,
                'from': today,
                'to': today
            })
            
            meetings = response.json().get('result', [])
            busy_times = []
            
            for meeting in meetings:
                if meeting.get('DATE_FROM') and meeting.get('DATE_TO'):
                    busy_times.append({
                        'start': meeting['DATE_FROM'],
                        'end': meeting['DATE_TO']
                    })
            
            # Сортируем по времени начала
            busy_times.sort(key=lambda x: x['start'])
            
            # Рабочий день: 9:00 - 18:00
            work_start = datetime.fromisoformat(f'{today}T09:00:00')
            work_end = datetime.fromisoformat(f'{today}T18:00:00')
            
            free_blocks = []
            current_time = work_start
            
            for busy in busy_times:
                busy_start = datetime.fromisoformat(busy['start'])
                
                # Если есть свободное время до встречи
                if current_time < busy_start:
                    duration = (busy_start - current_time).total_seconds() / 60  # в минутах
                    if duration >= 30:  # Минимум 30 минут
                        free_blocks.append({
                            'start': current_time.strftime('%H:%M'),
                            'end': busy_start.strftime('%H:%M'),
                            'duration_minutes': int(duration)
                        })
                
                current_time = max(current_time, datetime.fromisoformat(busy['end']))
            
            # Проверяем время после последней встречи
            if current_time < work_end:
                duration = (work_end - current_time).total_seconds() / 60
                if duration >= 30:
                    free_blocks.append({
                        'start': current_time.strftime('%H:%M'),
                        'end': work_end.strftime('%H:%M'),
                        'duration_minutes': int(duration)
                    })
            
            return free_blocks
            
        except Exception as e:
            print(f'Ошибка расчета свободного времени: {e}')
            return []
    
    def _generate_recommendations(self, tasks: List[Dict], meetings_info: Dict = None) -> List[str]:
        """Генерирует рекомендации по планированию"""
        recommendations = []
        
        high_priority_count = len([t for t in tasks if t.get('calculated_priority', 0) >= 3])
        if high_priority_count > 5:
            recommendations.append('Много высокоприоритетных задач. Рекомендуется делегирование.')
        
        deadline_tasks = [t for t in tasks if t.get('deadline')]
        if deadline_tasks:
            recommendations.append(f'Сегодня дедлайн у {len(deadline_tasks)} задач.')
        
        if meetings_info:
            meeting_hours = meetings_info.get('total_hours', 0)
            if meeting_hours > 6:
                recommendations.append('Очень много встреч сегодня. Рассмотрите возможность переноса некоторых.')
            elif meeting_hours < 1:
                recommendations.append('Мало встреч сегодня. Хорошее время для фокусированной работы над задачами.')
        
        return recommendations
