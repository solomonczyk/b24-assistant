from datetime import datetime, timedelta
from typing import List, Dict, Optional
import requests
from config import Config

class CalendarManager:
    def __init__(self):
        self.b24_url = Config.B24_WEBHOOK_URL
        
    async def get_calendar_events(self, user_id: int, date_from: str = None, date_to: str = None) -> List[Dict]:
        """Получает события календаря пользователя"""
        try:
            if not date_from:
                date_from = datetime.now().strftime('%Y-%m-%d')
            if not date_to:
                date_to = (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
                
            response = requests.get(f'{self.b24_url}calendar.event.get', params={
                'type': 'user',
                'ownerId': user_id,
                'from': date_from,
                'to': date_to
            })
            
            return response.json().get('result', [])
        except Exception as e:
            print(f'Ошибка получения событий календаря: {e}')
            return []
    
    async def get_busy_slots(self, user_id: int, date: str = None) -> List[Dict]:
        """Получает занятые слоты времени пользователя"""
        try:
            if not date:
                date = datetime.now().strftime('%Y-%m-%d')
                
            events = await self.get_calendar_events(user_id, date, date)
            busy_slots = []
            
            for event in events:
                busy_slots.append({
                    'start': event.get('DATE_FROM'),
                    'end': event.get('DATE_TO'),
                    'title': event.get('TITLE'),
                    'type': event.get('EVENT_TYPE', 'meeting')
                })
            
            return sorted(busy_slots, key=lambda x: x['start'])
        except Exception as e:
            print(f'Ошибка получения занятых слотов: {e}')
            return []
    
    async def get_free_slots(self, user_id: int, date: str = None, duration_minutes: int = 60) -> List[Dict]:
        """Получает свободные слоты времени для встреч"""
        try:
            if not date:
                date = datetime.now().strftime('%Y-%m-%d')
                
            busy_slots = await self.get_busy_slots(user_id, date)
            free_slots = []
            
            # Рабочие часы: 9:00 - 18:00
            work_start = datetime.fromisoformat(f'{date}T09:00:00')
            work_end = datetime.fromisoformat(f'{date}T18:00:00')
            
            current_time = work_start
            
            while current_time + timedelta(minutes=duration_minutes) <= work_end:
                slot_end = current_time + timedelta(minutes=duration_minutes)
                
                # Проверяем, не пересекается ли слот с занятым временем
                is_free = True
                for busy in busy_slots:
                    busy_start = datetime.fromisoformat(busy['start'])
                    busy_end = datetime.fromisoformat(busy['end'])
                    
                    if (current_time < busy_end and slot_end > busy_start):
                        is_free = False
                        break
                
                if is_free:
                    free_slots.append({
                        'start': current_time.isoformat(),
                        'end': slot_end.isoformat(),
                        'duration': duration_minutes
                    })
                
                current_time += timedelta(minutes=30)  # Шаг 30 минут
            
            return free_slots
            
        except Exception as e:
            print(f'Ошибка получения свободных слотов: {e}')
            return []
    
    async def optimize_schedule(self, user_id: int, date: str = None) -> Dict:
        """Оптимизирует расписание на день"""
        try:
            if not date:
                date = datetime.now().strftime('%Y-%m-%d')
                
            events = await self.get_calendar_events(user_id, date, date)
            busy_slots = await self.get_busy_slots(user_id, date)
            free_slots = await self.get_free_slots(user_id, date)
            
            # Анализ эффективности расписания
            total_work_hours = 9  # 9 рабочих часов
            busy_hours = sum([
                (datetime.fromisoformat(slot['end']) - datetime.fromisoformat(slot['start'])).total_seconds() / 3600
                for slot in busy_slots
            ])
            
            efficiency = (busy_hours / total_work_hours) * 100
            
            # Рекомендации по оптимизации
            recommendations = []
            
            if efficiency < 50:
                recommendations.append('Низкая загруженность дня. Рекомендуется добавить задачи или встречи.')
            elif efficiency > 90:
                recommendations.append('Высокая загруженность. Рекомендуется оставить время для непредвиденных задач.')
            
            # Анализ распределения встреч
            morning_meetings = len([e for e in events if datetime.fromisoformat(e['DATE_FROM']).hour < 12])
            afternoon_meetings = len([e for e in events if datetime.fromisoformat(e['DATE_FROM']).hour >= 12])
            
            if morning_meetings > afternoon_meetings * 2:
                recommendations.append('Много встреч утром. Рекомендуется перенести часть на вторую половину дня.')
            elif afternoon_meetings > morning_meetings * 2:
                recommendations.append('Много встреч во второй половине дня. Рекомендуется распределить равномернее.')
            
            return {
                'date': date,
                'total_events': len(events),
                'busy_hours': round(busy_hours, 2),
                'free_hours': round(total_work_hours - busy_hours, 2),
                'efficiency_percent': round(efficiency, 1),
                'free_slots': free_slots,
                'recommendations': recommendations
            }
            
        except Exception as e:
            print(f'Ошибка оптимизации расписания: {e}')
            return {}
    
    async def get_weekly_overview(self, user_id: int) -> Dict:
        """Получает обзор недели"""
        try:
            week_start = datetime.now() - timedelta(days=datetime.now().weekday())
            week_end = week_start + timedelta(days=6)
            
            events = await self.get_calendar_events(
                user_id, 
                week_start.strftime('%Y-%m-%d'),
                week_end.strftime('%Y-%m-%d')
            )
            
            # Группируем события по дням недели
            weekly_data = {}
            for i in range(7):
                day_date = week_start + timedelta(days=i)
                day_key = day_date.strftime('%Y-%m-%d')
                weekly_data[day_key] = {
                    'date': day_key,
                    'day_name': day_date.strftime('%A'),
                    'events': [],
                    'total_events': 0,
                    'busy_hours': 0
                }
            
            # Заполняем данными
            for event in events:
                event_date = event.get('DATE_FROM')[:10]  # Берем только дату
                if event_date in weekly_data:
                    weekly_data[event_date]['events'].append(event)
                    weekly_data[event_date]['total_events'] += 1
                    
                    # Считаем часы
                    start = datetime.fromisoformat(event['DATE_FROM'])
                    end = datetime.fromisoformat(event['DATE_TO'])
                    duration = (end - start).total_seconds() / 3600
                    weekly_data[event_date]['busy_hours'] += duration
            
            return {
                'week_start': week_start.strftime('%Y-%m-%d'),
                'week_end': week_end.strftime('%Y-%m-%d'),
                'total_events': len(events),
                'daily_data': list(weekly_data.values())
            }
            
        except Exception as e:
            print(f'Ошибка получения недельного обзора: {e}')
            return {}
