import logging
import aiohttp


logger = logging.getLogger(__name__)


async def get_game_info(app_id):
    async with aiohttp.ClientSession() as session:
        async with session.get(f"https://store.steampowered.com/api/appdetails?appids={app_id}&cc=ru", timeout=10) as response:
            logger.info(f"Идет оращение к Steam API app_id = {app_id}")
            data = await response.json()
            key = str(app_id)
            if data is None:
                logger.warning(f"Steam API ответил Null app_id = {app_id}")
                return None
            if not data[key]["success"]:
                logger.warning(f"Steam API ответил что инфармации по игре нет app_id = {app_id}")
                return None
            if data[key]["data"]["is_free"]:
                logger.info(f"Steam API ответил что игра бесплатная app_id = {app_id}")
                return (data[key]["data"]["name"], 0, 'Бесплатная')
            logger.info(f"Steam API вернул цену игры app_id = {app_id}")
            return (data[key]["data"]["name"], data[key]["data"]["price_overview"]["final"], data[key]["data"]["price_overview"]["final_formatted"])

def parse_app_id(url):
    try:
        res = url.split("/")[4]
        logger.info(f"Получилось извлеч app_id из ссылки пользователя {res}")
        return int(res) if res.isdigit() else None
    except IndexError as e:
        logger.exception(f"Пользователь ввёл некорректную ссылку: {e}")
        return None
