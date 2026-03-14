import asyncio
import aiohttp
from typing import Dict

from app.core.config import settings
from app.clients.base import Client


class DeribitClient(Client):
    """
    Клиент для получения цен с биржи Deribit.
    """

    def __init__(self, timeout: int = 10):
        """
        Инициализация клиента Deribit.
        :param timeout: Таймаут для HTTP-запросов (секунды)
        """
        self.base_url = settings.DERIBIT_URL  
        self.tickers = settings.TICKERS      
        self.timeout = timeout                

    async def _fetch_price(self, session: aiohttp.ClientSession, ticker: str, index_name: str):
        """
        Получение цены для одного тикера
        :param session: Асинхронная сессия aiohttp
        :param ticker: Название тикера (например, 'BTC', 'ETH')
        :param index_name: Название индекса на бирже
        :return: Кортеж (тиккер, цена)
        """
        async with session.get(
            self.base_url,
            params={"index_name": index_name},
        ) as response:

            response.raise_for_status()

            data = await response.json()

            return ticker, float(data["result"]["index_price"])

    async def fetch_prices(self) -> Dict[str, float]:
        """
        Асинхронное получение цен для всех тикеров
        :return: Словарь с парами {тиккер: цена}
        """
        timeout = aiohttp.ClientTimeout(total=self.timeout)

        async with aiohttp.ClientSession(timeout=timeout) as session:

            tasks = [
                self._fetch_price(session, ticker, index)
                for ticker, index in self.tickers.items()
            ]

            results = await asyncio.gather(*tasks)

        return dict(results)
