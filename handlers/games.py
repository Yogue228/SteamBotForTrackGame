import logging
from time import time
from aiogram import Router, F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message, CallbackQuery
from database.queries import add_user_game, add_game, user_list_for_del, delete_game, delete_unsed_game, user_list, user_list_with_game_price, new_price_for_game, replace_last_check_user, get_last_check_user
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from services.steam import get_game_info, parse_app_id
from handlers.menu import get_main_keyboard
from aiogram import Dispatcher
from handlers.settings import INTERVAL_FOR_CHECK_PRICE_GAME_IN_MIN
import aiosqlite

router_games = Router()
logger = logging.getLogger(__name__)

class GameStates(StatesGroup):
    waiting_url = State()

def is_correct_url(message:Message) -> bool:
    logger.info(f"Проверка корректности ссылки пользователя tg_id = {message.from_user.id} message = {message.text}")
    return message.text.startswith("https://store.steampowered.com/app/")

def incorrect_input() -> str:
    return "Проверь ссылку! Она должна выглядеть так: https://store.steampowered.com/app/айди_игры/название_игры/"

@router_games.message(F.text == "/cancel")#доработать 
async def cancel_url_request(message:Message, state: FSMContext):
    logger.info(f"Пользователь отменил свое действие tg_id = {message.from_user.id}")
    await message.answer("Успешно! Выбери другое действие.", reply_markup=get_main_keyboard())
    await state.clear()

@router_games.message(F.text == "Добавить игру")
async def add_game_bot(message: Message, state: FSMContext):
    logger.info(f"Пользователь выбрал действие <<Добавить игру>> tg_id = {message.from_user.id}")
    await message.answer("Отлично! Теперь отправь мне ссылку на игру.")
    await state.set_state(GameStates.waiting_url)

#Пользователь шлет сообщение в бота и он его ловит в эту функцию обрабатывает добавляет в бд 
@router_games.message(GameStates.waiting_url, is_correct_url)
async def get_valid_url_for_add(message: Message, state: FSMContext, db: aiosqlite.Connection):
    logger.info(f"Получена ссылка от пользователя на добавление игры tg_id = {message.from_user.id}")
    logger.info(f"get_valid_url_for_add обралась к parse_app_id")
    if id_game := parse_app_id(message.text):
        logger.info(f"get_valid_url_for_add обралась к get_game_info")
        if game_info := await get_game_info(id_game):
            name, price, final_price = game_info
            user_id = message.from_user.id
            logger.info(f"get_valid_url_for_add обралась к add_game")
            await add_game(db, id_game, name, price, final_price)
            logger.info(f"get_valid_url_for_add обралась к add_user_game")
            await add_user_game(db, user_id, id_game)
            await message.answer(f"Готово! Твоя игра {name} успешно добавлена. Ёе цена в данный момент: {final_price}")
        else:
            logger.warning(f"Информации по игре отсутствует app_id = {id_game}")
            await message.answer("К сожалению информации по твоей игре нет :(")
        logger.info(f"Снято состояние ожидания ссылки с пользователя tg_id = {message.from_user.id}")
        await state.clear()
    else:
        logger.warning(f"Пользователь ввел некорректную ссылку tg_id = {message.from_user.id}")
        await message.answer(incorrect_input())

@router_games.message(GameStates.waiting_url)
async def get_invalid_url_for_add(message: Message):
    logger.info(f"Ответ пользователю что его ссылка не корректна tg_id = {message.from_user.id}")
    await message.answer(incorrect_input())

@router_games.message(F.text == "Удалить игру")
async def del_game(message: Message, db:aiosqlite.Connection):
    logger.info(f"Пользователь выбрал дейсвтие <<Удалить игру>> tg_id = {message.from_user.id}")
    menu = InlineKeyboardMarkup(
        inline_keyboard=[],
    )
    logger.info("del_game обратилась к user_list_for_del")
    if answer_db := await user_list_for_del(db, message.from_user.id):
        logger.info(f"Сбор списка игр для пользователя tg_id = {message.from_user.id}")
        for name_game, id_game in answer_db:
            menu.inline_keyboard.append([InlineKeyboardButton(text=name_game, callback_data = f"del:{id_game}")])
        await message.answer("Выбери какую игру удаляем.", reply_markup=menu)
    else:
        logger.warning(f"У пользователя нет игр tg_id = {message.from_user.id}")
        await message.answer("У тебя пока нет игр.")

@router_games.callback_query(F.data.startswith("del:"))
async def delete_game_from_db(callback: CallbackQuery, db: aiosqlite.Connection):
    await callback.answer()
    tg_id = callback.from_user.id
    game_id = int(callback.data.split(":")[1])
    logger.info(f"Пользователь нажал на кнопку удаления игры из его списка tg_id = {tg_id}, id_game = {game_id}")
    logger.info("delete_game_from_db обратилась к delete_game")
    await delete_game(db, tg_id, game_id)
    await callback.message.edit_text("Игра успешно удалена!")  
    logger.info("delete_game_from_db обратилась к delete_unsed_game")
    await delete_unsed_game(db)

@router_games.message(F.text == "Список")
async def game_list_for_user(message: Message, db: aiosqlite.Connection):
    tg_id = message.from_user.id
    logger.info(f"Пользователь выполнил запрос на вывод списка его игр tg_id = {tg_id}")
    logger.info(f"game_list_for_user обратилась к user_list tg_id = {tg_id}")
    if answer_db := await user_list(db, tg_id):
        answer_for_user = []
        for name_game, price in answer_db:
            answer_for_user.append(f"{name_game}: {price}")
        await message.answer("\n".join(answer_for_user))
    else:
        logger.warning(f"У пользователя нет выбранных игр tg_id = {tg_id}")
        await message.answer("У тебя пока нет игр.")

@router_games.message(F.text == "Проверить цены")
async def check_price_games(message: Message, db: aiosqlite.Connection, list_game_id_price_for_send: list):
    tg_id = message.from_user.id
    logger.info("check_price_games обратилась к user_list_with_game_price")
    if answer_db := await user_list_with_game_price(db, tg_id):
        logger.info(f"check_price_games обратилась к get_last_check_user tg_id = {tg_id}")
        last_check = await get_last_check_user(db, tg_id)
        time_now = int(time())
        diff = (time_now - last_check["last_check"]) // 60
        if INTERVAL_FOR_CHECK_PRICE_GAME_IN_MIN <= diff:
            logger.info(f"check_price_games обратилась к replace_last_check_user tg_id = {tg_id}")            
            await replace_last_check_user(db, tg_id, time_now)
            answer_for_user = []
            for name_game, id_game, price_kopeck in answer_db:
                if (steam_response := await get_game_info(id_game)): 
                    _, final_price, price_formated = steam_response
                    if final_price != price_kopeck:
                        await new_price_for_game(db, id_game, final_price, price_formated)
                        answer_for_user.append(f"{name_game}: {price_formated}")
                        if not any(id_game == tpl[0] for tpl in dp["list_game_id_price_for_send"]):
                            list_game_id_price_for_send.append((id_game, final_price, price_formated))
                else:
                    answer_for_user.append(f"По этой игре не удалось найти информацию: {name_game}")         
            if answer_for_user:
                await message.answer("\n".join(answer_for_user))
            else:
                logger.warning(f"В списке игр пользователя измнение цен не произошло tg_id = {tg_id}")
                await message.answer("Твои игры в цене не изменились.")
        else:
            logger.warning(f"У пользователя не прошло достаточно времени с последнего вызова game_list_for_user tg_id = {tg_id}")
            await message.answer(f"Еще не прошло {INTERVAL_FOR_CHECK_PRICE_GAME_IN_MIN} мин. с последнего вызова. Осталось: {INTERVAL_FOR_CHECK_PRICE_GAME_IN_MIN - diff} мин.")   
    else:
        logger.warning(f"У пользователя нет игр в списке для проверки цен tg_id = {tg_id}")
        await message.answer("У тебя пока нет игр.")

@router_games.message()
async def other(message: Message):
    logger.warning(f"Пользователь отправил некореектное сообщение tg_id = {message.from_user.id}")
    await message.answer("Я тебя не понял! Посмотри еще раз что я умею.", reply_markup=get_main_keyboard())

