import pytest
from unittest.mock import AsyncMock, patch

from app.services.price_service import PriceService

@pytest.mark.asyncio
async def test_get_all_prices():

    session = AsyncMock()

    service = PriceService(session)

    mock_data = ["price1", "price2"]

    service.repository.get_all_by_ticker = AsyncMock(return_value=mock_data)

    result = await service.get_all_prices("BTC_USD")

    assert result == mock_data


@pytest.mark.asyncio
async def test_get_latest_price_from_cache():

    session = AsyncMock()

    service = PriceService(session)

    with patch("app.services.price_service.redis_client") as redis_mock:

        redis_mock.get = AsyncMock(return_value='{"id":1, "ticker":"BTC_USD", "price":70000, "time":1773528840}')

        result = await service.get_latest_price("BTC_USD")

        assert result["id"] == 1
        assert result["ticker"] == "BTC_USD"
        assert result["price"] == 70000
        assert result["source"] == "redis"



@pytest.mark.asyncio
async def test_get_latest_price_from_db():

    session = AsyncMock()

    service = PriceService(session)

    mock_price = AsyncMock()
    mock_price.price = 71000
    mock_price.time = 123456
    mock_price.ticker = "BTC_USD"

    service.repository.get_latest = AsyncMock(return_value=mock_price)

    with patch("app.services.price_service.redis_client") as redis_mock:

        redis_mock.get = AsyncMock(return_value=None)
        redis_mock.set = AsyncMock()

        result = await service.get_latest_price("BTC_USD")

        assert result["ticker"] == "BTC_USD"
        assert result["price"] == 71000
        assert result["source"] == "db"



@pytest.mark.asyncio
async def test_get_price_by_date():
    """Тестирует получение цен по диапазону дат"""
    
    session = AsyncMock()
    service = PriceService(session)
    
    from_ts = 1700000000
    to_ts = 1700086400
    mock_prices = [
        AsyncMock(ticker="BTC_USD", price=70000, time=1700010000),
        AsyncMock(ticker="BTC_USD", price=71000, time=1700020000),
    ]
    
    service.repository.get_by_date = AsyncMock(return_value=mock_prices)
    
    result = await service.get_price_by_date("btc_usd", from_ts, to_ts)
    
    assert result == mock_prices
    assert len(result) == 2
    assert result[0].price == 70000
    assert result[1].price == 71000
    
    service.repository.get_by_date.assert_awaited_once_with(
        "BTC_USD", 
        from_ts,
        to_ts
    )
