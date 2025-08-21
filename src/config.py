import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    B24_WEBHOOK_URL = os.getenv('B24_WEBHOOK_URL', 'https://b24-ojmx16.bitrix24.ru/rest/1/uc51ezofwxjffoib/')
    B24_USER_ID = os.getenv('B24_USER_ID')
    APP_NAME = 'B24 Assistant'
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./b24_assistant.db')
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FILE = 'logs/app.log'
