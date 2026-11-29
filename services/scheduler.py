import logging
from database.queries import get_all_games, get_users_for_game, new_price_for_game
from services.steam import get_game_info
from aiosqlite import Connection
from collections import defaultdict
from aiogram import Dispatcher

logger = logging.getLogger(__name__)

async def check_difference_price_games(db: Connection, dp: Dispatcher):
    logger.info("Внутри функции check_difference_price_games произошло обращение к get_all_games")
    async for id_game, db_price in get_all_games(db):
        logger.info("Внутри функции check_difference_price_games произошло обращение к get_game_info")
        if (steam_response := await get_game_info(id_game)):
            _, steam_price, formated_price_steam = steam_response
            if db_price != steam_price:
                dp["list_game_id_price_for_send"].append((id_game, formated_price_steam, db_price))
                logger.info("Внутри функции check_difference_price_games произошло обращение к new_price_for_game")
                await new_price_for_game(db, id_game, steam_price, formated_price_steam)

async def send_price_change_notifications(bot, db: Connection, dp: Dispatcher):#изменить в readme
    dict_for_send = defaultdict(str)
    for id_game, new_formated_price, old_formated_price in dp["list_game_id_price_for_send"]:
        logger.info("Внутри функции send_price_change_notifications произошло обращение к get_users_for_game")
        async for tg_id, name_game in get_users_for_game(db, id_game):
            dict_for_send[tg_id] += f"{name_game}: {old_formated_price} -> {new_formated_price}\n" 
    logger.info("Началась рассылка пользователям о изменении цен")
    for tg_id, message in dict_for_send.items():
        await bot.send_message(tg_id, f"Вот список игр которые изменили свою цену:\n{message}")
    dp["list_game_id_price_for_send"].clear()

async def wrapper_for_scheduler_func(bot, db, dp):
    try:
        await check_difference_price_games(db, dp)
        await send_price_change_notifications(bot, db, dp)
    except Exception as e:
        logger.error(f"Ошибка в планировщике: {e}", exc_info=True)