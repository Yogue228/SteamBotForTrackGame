import logging
from config import BOT_TOKEN, DB_PATH
from aiogram import Bot, Dispatcher
from database.db import init_db
from handlers.menu import router_menu
from services.scheduler import wrapper_for_scheduler_func
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from handlers.games import router_games
from handlers.settings import CHECK_INTERVAL_HOURS
import asyncio
import aiosqlite


bot = Bot(BOT_TOKEN)

dp = Dispatcher()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.FileHandler("bot.log"),  
        logging.StreamHandler()         
    ]
)

logger = logging.getLogger(__name__)

async def main():
    await init_db()
    dp.include_router(router_menu)
    dp.include_router(router_games)
    logger.info("Подключение к базе данных")
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        await db.execute("PRAGMA journal_mode = WAL;")
        await db.execute("PRAGMA foreign_keys = ON;")
        dp["list_game_id_price_for_send"] = []
        dp["db"] = db 
        scheduler = AsyncIOScheduler()
        scheduler.add_job(wrapper_for_scheduler_func, "interval", hours=CHECK_INTERVAL_HOURS, args=[bot, db, dp])
        scheduler.start()
        logger.info("Бот запустися")
        await dp.start_polling(bot)

asyncio.run(main())

