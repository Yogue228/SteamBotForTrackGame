import pytest
from services.steam import parse_app_id, get_game_info
from unittest.mock import AsyncMock, MagicMock, patch

def test_valid_input_user():
    res = parse_app_id("https://store.steampowered.com/app/220/HalfLife_2/")
    assert res == 220

def test_url_without_app_id():
    res = parse_app_id("https://store.steampowered.com/")
    assert res is None

def test_url_with_letter_app_id():
    res = parse_app_id("https://store.steampowered.com/app/asddsa/HalfLife_2/")
    assert res is None

def test_not_url():
    res = parse_app_id("asdasdasd")
    assert res is None

@pytest.fixture
def mock_steam_get():
    mock_response = MagicMock()
    mock_response.json = AsyncMock()

    mock_session = MagicMock()
    mock_session.__aenter__ = AsyncMock(return_value=mock_session)
    mock_session.__aexit__ = AsyncMock(return_value=False)
    mock_session.get.return_value.__aenter__ = AsyncMock(return_value=mock_response)
    mock_session.get.return_value.__aexit__ = AsyncMock(return_value=False)

    with patch("services.steam.aiohttp.ClientSession", return_value=mock_session):
        yield mock_response

@pytest.mark.asyncio                                                                    
async def test_name_price_price_formated(mock_steam_get):
    mock_steam_get.json.return_value = {
        "220": {
                "success": True,
                "data": {
                        "type": "game",
                        "is_free": False,
                        "name": "Half-Life 2",
                        "price_overview":{
                                        "final": 44500,
                                        "final_formatted": "445 руб."}}}}

    res = await get_game_info(220)
    assert res == ("Half-Life 2", 44500, "445 руб.")

@pytest.mark.asyncio    
async def test_response_steam_return_null(mock_steam_get):
    mock_steam_get.json.return_value = None
    res = await get_game_info("asdasdasd")
    assert res is None

@pytest.mark.asyncio
async def test_success_is_false(mock_steam_get):
    mock_steam_get.json.return_value = {"123":{"success":False}}
    res = await get_game_info(123)
    assert res is None

@pytest.mark.asyncio
async def test_with_free_game(mock_steam_get):
    mock_steam_get.json.return_value = {"570":{
                                "success": True,
                                "data":{
                                    "name": "Dota 2",
                                    "is_free": True,
                    }    
                }   
            }             

    res = await get_game_info(570)
    assert res == ("Dota 2", 0, "Бесплатная")




