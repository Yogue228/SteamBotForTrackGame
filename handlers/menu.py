import logging
from aiogram import Router, F
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, Message
from database.queries import check_user, add_user
import aiosqlite

router_menu = Router()
logger = logging.getLogger(__name__)

def get_main_keyboard():
    logger.info("Инифиилизация меню с кнопками")
    menu = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Добавить игру"), KeyboardButton(text="Удалить игру")],
            [KeyboardButton(text="Список"), KeyboardButton(text="Проверить цены")],
        ],
        resize_keyboard=True
    )
    return menu

@router_menu.message(F.text == "/start")
async def start_message(message: Message, db: aiosqlite.Connection):
    logger.info(f"Ответ на сообшение /start tg_id = {message.from_user.id}")
    logger.info(f"Проверка есть ли пользователь в БД tg_id = {message.from_user.id}")
    if not await check_user(db, message.from_user.id):
        logger.info("Пользваотель добавлен в БД")
        await add_user(db, message.from_user.id)
    await message.answer("Привет! Я помогаю отслеживать скидки на игры. Отправь мне ссылку на нужную игру, и я сообщу, когда её цена изменится.", reply_markup=get_main_keyboard())

