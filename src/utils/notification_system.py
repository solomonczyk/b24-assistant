"""
Система уведомлений для B24 Assistant
Отправляет уведомления через различные каналы
"""
import asyncio
import schedule
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from threading import Thread
import requests
from config import Config

class NotificationSystem:
    def __init__(self):
        self.b24_url = Config.B24_WEBHOOK_URL
        self.active_notifications = {}
        self.notification_thread = None
        self.running = False
    
    def start_notification_service(self):
        """Запускает фоновый сервис уведомлений"""
        if not self.running:
            self.running = True
            self.notification_thread = Thread(target=self._run_scheduler, daemon=True)
            self.notification_thread.start()
            print("🔔 Система уведомлений запущена")
    
    def stop_notification_service(self):
        """Останавливает сервис уведомлений"""
        self.running = False
        print("🔕 Система уведомлений остановлена")
    
    def _run_scheduler(self):
        """Основной цикл планировщика уведомлений"""
        # Проверяем напоминания каждую минуту
        schedule.every().minute.do(self._check_reminders)
        
        # Ежедневное планирование в 8:00
        schedule.every().day.at("08:00").do(self._send_daily_plan)
        
        # Еженедельный отчет по понедельникам в 9:00
        schedule.every().monday.at("09:00").do(self._send_weekly_report)
        
        while self.running:
            schedule.run_pending()
            time.sleep(30)  # Проверяем каждые 30 секунд
    
    async def _check_reminders(self):
        """Проверяет активные напоминания"""
        try:
            current_time = datetime.now()
            
            # Получаем все активные напоминания
            response = requests.get(f'{self.b24_url}tasks.task.list', params={
                'filter[TITLE]': '%Напоминание%',
                'filter[STATUS]': [1, 2, 3]  # Активные
            })
            
            reminders = response.json().get('result', [])
            
            for reminder in reminders:
                deadline = reminder.get('DEADLINE')
                if deadline:
                    reminder_time = datetime.fromisoformat(deadline)
                    
                    # Если время напоминания наступило
                    if reminder_time <= current_time:
                        await self._send_reminder_notification(reminder)
                        
        except Exception as e:
            print(f'Ошибка проверки напоминаний: {e}')
    
    async def _send_reminder_notification(self, reminder: Dict):
        """Отправляет уведомление о напоминании"""
        try:
            user_id = reminder.get('RESPONSIBLE_ID')
            title = reminder.get('TITLE', 'Напоминание')
            description = reminder.get('DESCRIPTION', '')
            
            # Отправляем уведомление в Битрикс24
            notification_text = f"⏰ {title}"
            if description:
                notification_text += f"\n📝 {description}"
            
            # Создаем уведомление в ленте
            requests.post(f'{self.b24_url}log.blogpost.add', json={
                'fields': {
                    'POST_TITLE': title,
                    'POST_MESSAGE': notification_text,
                    'DEST': [f'U{user_id}'],  # Отправляем конкретному пользователю
                    'SPERM': ['U' + str(user_id)]
                }
            })
            
            # Отмечаем напоминание как выполненное
            requests.post(f'{self.b24_url}tasks.task.update', json={
                'taskId': reminder['ID'],
                'fields': {'STATUS': 5}  # Завершено
            })
            
            print(f"✅ Отправлено напоминание: {title}")
            
        except Exception as e:
            print(f'Ошибка отправки напоминания: {e}')
    
    async def _send_daily_plan(self):
        """Отправляет ежедневный план всем активным пользователям"""
        try:
            # Получаем список активных пользователей
            response = requests.get(f'{self.b24_url}user.get', params={'ACTIVE': 'Y'})
            users = response.json().get('result', [])
            
            for user in users[:5]:  # Ограничиваем для демо
                user_id = user['ID']
                await self._generate_and_send_daily_plan(user_id)
                
        except Exception as e:
            print(f'Ошибка отправки ежедневных планов: {e}')
    
    async def _generate_and_send_daily_plan(self, user_id: int):
        """Генерирует и отправляет план дня пользователю"""
        try:
            # Импортируем планировщик локально, чтобы избежать циклических импортов
            from modules.planner.day_planner import DayPlanner
            
            planner = DayPlanner()
            plan = await planner.generate_daily_plan(user_id)
            
            # Формируем сообщение
            message = f"""📅 План на {plan['date']}
            
📋 Задач на сегодня: {plan['total_tasks']}
🔥 Высокий приоритет: {plan['high_priority']}
🕐 Встреч: {plan.get('meetings', {}).get('total_meetings', 0)}
⏱️ Свободного времени: {len(plan.get('free_time_blocks', []))} блоков

💡 Рекомендации:
{chr(10).join(f'• {rec}' for rec in plan.get('recommendations', []))}"""

            # Отправляем в ленту пользователя
            requests.post(f'{self.b24_url}log.blogpost.add', json={
                'fields': {
                    'POST_TITLE': f'📅 План дня на {plan["date"]}',
                    'POST_MESSAGE': message,
                    'DEST': [f'U{user_id}'],
                    'SPERM': ['U' + str(user_id)]
                }
            })
            
            print(f"📅 Отправлен план дня пользователю {user_id}")
            
        except Exception as e:
            print(f'Ошибка генерации плана дня: {e}')
    
    async def _send_weekly_report(self):
        """Отправляет еженедельный отчет"""
        try:
            # Получаем список активных пользователей
            response = requests.get(f'{self.b24_url}user.get', params={'ACTIVE': 'Y'})
            users = response.json().get('result', [])
            
            for user in users[:5]:  # Ограничиваем для демо
                user_id = user['ID']
                await self._generate_and_send_weekly_report(user_id)
                
        except Exception as e:
            print(f'Ошибка отправки еженедельных отчетов: {e}')
    
    async def _generate_and_send_weekly_report(self, user_id: int):
        """Генерирует и отправляет еженедельный отчет"""
        try:
            from modules.calendar.calendar_manager import CalendarManager
            from modules.reminders.reminder_manager import ReminderManager
            
            calendar_manager = CalendarManager()
            reminder_manager = ReminderManager()
            
            # Получаем данные за неделю
            weekly_overview = await calendar_manager.get_weekly_overview(user_id)
            reminder_stats = await reminder_manager.get_reminder_statistics(user_id, 7)
            
            message = f"""📊 Еженедельный отчет
            
🗓️ Встреч за неделю: {weekly_overview.get('total_events', 0)}
✅ Выполнено напоминаний: {reminder_stats.get('completed_reminders', 0)}
⚠️ Просрочено: {reminder_stats.get('overdue_reminders', 0)}
📈 Процент выполнения: {reminder_stats.get('completion_rate', 0)}%

🎯 На следующую неделю:
• Запланируйте время для важных задач
• Проверьте календарь на конфликты
• Обновите напоминания"""

            # Отправляем отчет
            requests.post(f'{self.b24_url}log.blogpost.add', json={
                'fields': {
                    'POST_TITLE': '📊 Еженедельный отчет',
                    'POST_MESSAGE': message,
                    'DEST': [f'U{user_id}'],
                    'SPERM': ['U' + str(user_id)]
                }
            })
            
            print(f"📊 Отправлен еженедельный отчет пользователю {user_id}")
            
        except Exception as e:
            print(f'Ошибка генерации еженедельного отчета: {e}')
    
    async def send_custom_notification(self, user_id: int, title: str, message: str, 
                                     notification_type: str = 'info'):
        """Отправляет кастомное уведомление пользователю"""
        try:
            # Иконки для разных типов уведомлений
            icons = {
                'info': 'ℹ️',
                'success': '✅',
                'warning': '⚠️',
                'error': '❌',
                'reminder': '⏰'
            }
            
            icon = icons.get(notification_type, 'ℹ️')
            formatted_message = f"{icon} {message}"
            
            # Отправляем уведомление
            response = requests.post(f'{self.b24_url}log.blogpost.add', json={
                'fields': {
                    'POST_TITLE': f'{icon} {title}',
                    'POST_MESSAGE': formatted_message,
                    'DEST': [f'U{user_id}'],
                    'SPERM': ['U' + str(user_id)]
                }
            })
            
            if response.status_code == 200:
                return {'success': True, 'message': 'Уведомление отправлено'}
            else:
                return {'success': False, 'error': 'Ошибка отправки'}
                
        except Exception as e:
            return {'success': False, 'error': str(e)}

# Глобальный экземпляр системы уведомлений
notification_system = NotificationSystem()
