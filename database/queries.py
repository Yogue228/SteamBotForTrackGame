import logging

logger = logging.getLogger(__name__)

async def check_user(db, user_id):
    logger.info("Была вызвана SQL функция check_user")
    async with db.execute("SELECT tg_id FROM tg_users WHERE tg_id = ?", (user_id,)) as cursor:       
        return bool(await cursor.fetchone())

async def add_user(db, user_id):
    logger.info("Была вызвана SQL функция add_user")
    await db.execute("INSERT OR IGNORE INTO tg_users (tg_id) VALUES (?)", (user_id,))
    await db.commit()

async def add_user_game(db, tg_id, game_id):
    logger.info("Была вызвана SQL функция add_user_game")
    await db.execute("INSERT INTO user_game (tg_id, id_game) VALUES (?, ?)", (tg_id, game_id))
    await db.commit()

async def add_game(db, id_game, name_game, price, final_price):
    logger.info("Была вызвана SQL функция add_game")
    await db.execute("INSERT OR IGNORE INTO games (id_game, name_game, price, final_price) VALUES (?, ?, ?, ?)", (id_game, name_game, price, final_price))
    await db.commit()

async def user_list(db, tg_id):
    logger.info("Была вызвана SQL функция user_list")
    async with db.execute("SELECT name_game, final_price FROM user_game JOIN games USING(id_game) WHERE tg_id = ?", (tg_id,)) as cursor:
        return await cursor.fetchall()

async def user_list_with_game_price(db, tg_id):
    logger.info("Была вызвана SQL функция user_list_with_game_price")
    async with db.execute("SELECT name_game, id_game, price FROM user_game JOIN games USING(id_game) WHERE tg_id = ?", (tg_id,)) as cursor:
        return await cursor.fetchall()

async def user_list_for_del(db, tg_id):
    logger.info("Была вызвана SQL функция user_list_for_del")
    async with db.execute("SELECT name_game, id_game FROM user_game JOIN games USING(id_game) WHERE tg_id = ?", (tg_id,)) as cursor:
        return await cursor.fetchall()
    
async def delete_game(db, tg_id, id_game):
    logger.info("Была вызвана SQL функция delete_game")
    await db.execute("DELETE FROM user_game WHERE tg_id = ? AND id_game = ? ", (tg_id, id_game))
    await db.commit()

async def delete_unsed_game(db):
    logger.info("Была вызвана SQL функция delete_unsed_game")
    await db.execute("DELETE FROM games WHERE id_game NOT IN (SELECT id_game FROM user_game)")
    await db.commit()

async def get_users_for_game(db, id_game):
    logger.info("Была вызвана SQL функция get_users_for_game")
    async with db.execute("SELECT tg_id, name_game FROM user_game JOIN games USING(id_game) WHERE id_game = ?", (id_game,)) as cursor:
        async for tpl in cursor:
            yield tpl    

async def get_all_games(db):
    logger.info("Была вызвана SQL функция get_all_games")
    async with db.execute("SELECT id_game, price FROM games") as cursor:
        async for tpl in cursor:
            yield tpl

async def new_price_for_game(db, id_game, price, final_price):
    logger.info("Была вызвана SQL функция new_price_for_game")
    await db.execute("UPDATE games SET price = ?, final_price = ? WHERE id_game = ?", (price, final_price, id_game))
    await db.commit()    

async def replace_last_check_user(db, tg_id, time):
    logger.info("Была вызвана SQL функция replace_last_check_user")
    await db.execute("UPDATE tg_users SET last_check = ? WHERE tg_id = ?", (time, tg_id))
    await db.commit()  

async def get_last_check_user(db, tg_id):
    logger.info("Была вызвана SQL функция get_last_check_user")
    async with db.execute("SELECT last_check FROM tg_users WHERE tg_id = ?", (tg_id,)) as cursor:
        return await cursor.fetchone()