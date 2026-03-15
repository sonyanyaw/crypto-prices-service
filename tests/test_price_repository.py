import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from app.repositories.price_repository import PriceRepository


@pytest.mark.asyncio
async def test_get_latest():

    session = AsyncMock()

    repo = PriceRepository(session)

    mock_result = MagicMock()

    mock_result.scalars.return_value.first.return_value = "price_object"

    session.execute = AsyncMock(return_value=mock_result)

    result = await repo.get_latest("BTC_USD")

    assert result == "price_object"


@pytest.mark.asyncio
async def test_get_all_by_ticker():
    """Тестирует получение всех цен для тикера"""
    
    session = AsyncMock()
    repo = PriceRepository(session)
    
    mock_result = MagicMock()
    mock_prices = [
        MagicMock(ticker="BTC_USD", price=70000, time=1700000000),
        MagicMock(ticker="BTC_USD", price=71000, time=1700000100),
    ]
    mock_result.scalars.return_value.all.return_value = mock_prices
    
    session.execute = AsyncMock(return_value=mock_result)
    
    result = await repo.get_all_by_ticker("btc_usd")
    
    assert result == mock_prices
    assert len(result) == 2
    assert result[0].price == 70000
    
    session.execute.assert_awaited_once()


@pytest.mark.asyncio
async def test_get_by_date():
    """Тестирует получение цен по диапазону времени"""
    
    session = AsyncMock()
    repo = PriceRepository(session)
    
    from_ts = 1700000000
    to_ts = 1700086400
    
    mock_result = MagicMock()
    mock_prices = [
        MagicMock(ticker="ETH_USD", price=3000, time=1700010000),
    ]
    mock_result.scalars.return_value.all.return_value = mock_prices
    
    session.execute = AsyncMock(return_value=mock_result)
    
    result = await repo.get_by_date("eth_usd", from_ts, to_ts)
    
    assert result == mock_prices
    assert result[0].price == 3000
    
    session.execute.assert_awaited_once()


@pytest.mark.asyncio
async def test_get_latest_not_found():
    """Тестирует случай, когда цена не найдена (возвращается None)"""
    
    session = AsyncMock()
    repo = PriceRepository(session)
    
    mock_result = MagicMock()
    mock_result.scalars.return_value.first.return_value = None
    
    session.execute = AsyncMock(return_value=mock_result)
    
    result = await repo.get_latest("nonexistent")
    
    assert result is None


@pytest.mark.asyncio
async def test_save_prices():
    """Тестирует сохранение цен в БД и кэширование в Redis"""
    
    session = AsyncMock()
    session.add_all = MagicMock()
    session.commit = AsyncMock() 
    
    repo = PriceRepository(session)
    
    prices = {"BTC_USD": 70000, "ETH_USD": 3000}
    timestamp = 1700000000
    
    with patch("app.repositories.price_repository.redis_client") as redis_mock:
        redis_mock.set = AsyncMock()
        
        mock_price_btc = MagicMock()
        mock_price_btc.ticker = "BTC_USD"
        mock_price_btc.price = 70000
        mock_price_btc.time = timestamp
        mock_price_btc.id = 1
        
        mock_price_eth = MagicMock()
        mock_price_eth.ticker = "ETH_USD"
        mock_price_eth.price = 3000
        mock_price_eth.time = timestamp
        mock_price_eth.id = 2
        
        with patch("app.repositories.price_repository.Price") as PriceMock:

            PriceMock.side_effect = [mock_price_btc, mock_price_eth]
            
            await repo.save_prices(prices, timestamp)
            
            session.add_all.assert_called_once()
            session.commit.assert_awaited_once()
            
            assert redis_mock.set.call_count == 2
            
            redis_mock.set.assert_any_call(
                "latest:BTC_USD",
                '{"id": 1, "ticker": "BTC_USD", "price": 70000, "time": 1700000000}',
                ex=60
            )
