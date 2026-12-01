import logging
import aiosqlite
from config import DB_PATH

logger = logging.getLogger(__name__)

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("PRAGMA foreign_keys = ON;")

        await db.execute("""CREATE TABLE IF NOT EXISTS tg_users (
                                tg_id INTEGER NOT NULL PRIMARY KEY,
                                last_check INTEGER DEFAULT 0
                                )
                                """)

        await db.execute("""CREATE TABLE IF NOT EXISTS games (
                                id_game INTEGER NOT NULL PRIMARY KEY,
                                name_game TEXT NOT NULL,
                                price INTEGER NOT NULL,
                                final_price TEXT NOT NULL
                                )
                                """)
        
        await db.execute("""CREATE TABLE IF NOT EXISTS user_game (
                                tg_id INTEGER NOT NULL,
                                id_game INTEGER NOT NULL,
                                PRIMARY KEY(tg_id, id_game),
                                FOREIGN KEY (tg_id) REFERENCES tg_users (tg_id) ON DELETE CASCADE,
                                FOREIGN KEY (id_game) REFERENCES games (id_game) ON DELETE CASCADE
                                )
                                """)
        logger.info(f"{DB_PATH} была инициализирована")
        await db.commit()