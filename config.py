from dotenv import load_dotenv
import os
import logging

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
DB_PATH = "Users_db.db"
logger = logging.getLogger(__name__)

if not BOT_TOKEN:
    logger.critical("BOT_TOKEN не найден")
    raise ValueError("BOT_TOKEN не найден - проверь файл .env")