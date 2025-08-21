from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import uvicorn
from datetime import datetime

from config import Config
from modules.planner.day_planner import DayPlanner
from modules.meetings.meeting_manager import MeetingManager
from modules.calendar.calendar_manager import CalendarManager
from modules.reminders.reminder_manager import ReminderManager
from utils.notification_system import notification_system

# Инициализация приложения
app = FastAPI(title=Config.APP_NAME, version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Инициализация модулей
day_planner = DayPlanner()
meeting_manager = MeetingManager()
calendar_manager = CalendarManager()
reminder_manager = ReminderManager()

# Запуск системы уведомлений
notification_system.start_notification_service()

# Pydantic модели для API
class TaskRequest(BaseModel):
    user_id: int
    date: Optional[str] = None

class MeetingRequest(BaseModel):
    title: str
    description: Optional[str] = ""
    start_time: str
    end_time: str
    attendees: List[int] = []
    location: Optional[str] = ""
    reminder: Optional[int] = 15
    color: Optional[str] = "#1E88E5"
    responsible_id: Optional[int] = None

class ReminderRequest(BaseModel):
    title: str
    description: Optional[str] = ""
    user_id: int
    reminder_time: str
    priority: Optional[str] = "normal"
    related_entity: Optional[str] = ""
    reminder_type: Optional[str] = "general"

class NotificationRequest(BaseModel):
    user_id: int
    title: str
    message: str
    notification_type: Optional[str] = "info"

# API endpoints

@app.get("/")
async def root():
    return {"message": "B24 Assistant API", "status": "running", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

# Планировщик дня
@app.post("/planner/daily-plan")
async def get_daily_plan(request: TaskRequest):
    try:
        plan = await day_planner.generate_daily_plan(request.user_id)
        return {"success": True, "data": plan}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/planner/tasks/{user_id}")
async def get_user_tasks(user_id: int, date: Optional[str] = None):
    try:
        if not date:
            date = datetime.now().strftime('%Y-%m-%d')
        tasks = await day_planner.get_today_tasks(user_id)
        prioritized_tasks = await day_planner.prioritize_tasks(tasks)
        return {"success": True, "data": prioritized_tasks}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Управление встречами
@app.post("/meetings/create")
async def create_meeting(request: MeetingRequest):
    try:
        result = await meeting_manager.create_meeting(request.dict())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/meetings/user/{user_id}")
async def get_user_meetings(user_id: int, date_from: Optional[str] = None, date_to: Optional[str] = None):
    try:
        meetings = await meeting_manager.get_user_meetings(user_id, date_from, date_to)
        return {"success": True, "data": meetings}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/meetings/suggest-time")
async def suggest_meeting_time(attendees: str, duration: int = 60):
    try:
        attendee_list = [int(x.strip()) for x in attendees.split(',') if x.strip()]
        suggestions = await meeting_manager.suggest_meeting_time(attendee_list, duration)
        return {"success": True, "data": suggestions}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/meetings/{meeting_id}")
async def update_meeting(meeting_id: int, updates: dict):
    try:
        result = await meeting_manager.update_meeting(meeting_id, updates)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/meetings/{meeting_id}")
async def delete_meeting(meeting_id: int):
    try:
        result = await meeting_manager.delete_meeting(meeting_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Управление календарем
@app.get("/calendar/events/{user_id}")
async def get_calendar_events(user_id: int, date_from: Optional[str] = None, date_to: Optional[str] = None):
    try:
        events = await calendar_manager.get_calendar_events(user_id, date_from, date_to)
        return {"success": True, "data": events}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/calendar/free-slots/{user_id}")
async def get_free_slots(user_id: int, date: Optional[str] = None, duration: int = 60):
    try:
        slots = await calendar_manager.get_free_slots(user_id, date, duration)
        return {"success": True, "data": slots}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/calendar/optimize/{user_id}")
async def optimize_schedule(user_id: int, date: Optional[str] = None):
    try:
        optimization = await calendar_manager.optimize_schedule(user_id, date)
        return {"success": True, "data": optimization}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/calendar/weekly/{user_id}")
async def get_weekly_overview(user_id: int):
    try:
        overview = await calendar_manager.get_weekly_overview(user_id)
        return {"success": True, "data": overview}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Система напоминаний
@app.post("/reminders/create")
async def create_reminder(request: ReminderRequest):
    try:
        result = await reminder_manager.create_reminder(request.dict())
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/reminders/user/{user_id}")
async def get_user_reminders(user_id: int, status: str = "active"):
    try:
        reminders = await reminder_manager.get_user_reminders(user_id, status)
        return {"success": True, "data": reminders}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/reminders/{reminder_id}/complete")
async def complete_reminder(reminder_id: int):
    try:
        result = await reminder_manager.mark_reminder_completed(reminder_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/reminders/statistics/{user_id}")
async def get_reminder_statistics(user_id: int, period_days: int = 30):
    try:
        stats = await reminder_manager.get_reminder_statistics(user_id, period_days)
        return {"success": True, "data": stats}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Система уведомлений
@app.post("/notifications/send")
async def send_notification(request: NotificationRequest):
    try:
        result = await notification_system.send_custom_notification(
            request.user_id, 
            request.title, 
            request.message, 
            request.notification_type
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/notifications/daily-plan/{user_id}")
async def send_daily_plan(user_id: int):
    try:
        await notification_system._generate_and_send_daily_plan(user_id)
        return {"success": True, "message": "План дня отправлен"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/notifications/status")
async def get_notification_status():
    return {
        "service_running": notification_system.running,
        "active_notifications": len(notification_system.active_notifications)
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8002)
