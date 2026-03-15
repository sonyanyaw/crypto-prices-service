import json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.models.price import Price
from app.db.redis import redis_client

class PriceRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all_by_ticker(self, ticker: str):
        """
        Асинхронно получает все цены для указанного тикера, отсортированные по возрастанию времени.
        :param ticker: Код тикера (например, 'BTC_USD').
        :return: Список объектов Price.
        """
        result = await self.session.execute(
            select(Price)
            .where(Price.ticker == ticker)
            .order_by(Price.time.asc())
        )

        return result.scalars().all()


    async def get_latest(self, ticker: str):
        """
        Асинхронно получает последнюю цену для указанного тикера.
        :param ticker: Код тикера (например, 'BTC_USD').
        :return: Объект Price или None, если не найден.
        """
        result = await self.session.execute(
            select(Price)
            .where(Price.ticker == ticker)
            .order_by(Price.time.desc())
            .limit(1)
        )
        return result.scalars().first()
    

    async def get_by_date(self, ticker: str, from_ts: int, to_ts: int):
        """
        Асинхронно получает цены для указанного тикера в заданном диапазоне времени.
        :param ticker: Код тикера (например, 'BTC_USD').
        :param from_ts: Начальное время (UNIX timestamp).
        :param to_ts: Конечное время (UNIX timestamp).
        :return: Список объектов Price в указанном диапазоне.
        """
        result = await self.session.execute(
            select(Price)
            .where(
                Price.ticker == ticker,
                Price.time >= from_ts,
                Price.time <= to_ts
            )
            .order_by(Price.time.asc())
        )
        return result.scalars().all()

    async def save_prices(self, prices: dict, time: int):
        """
        Асинхронно сохраняет несколько записей цены в базу данных и обновляет кэш Redis.
        :param prices: Словарь, где ключ - тикер (str), значение - цена (float).
        :param time: Время (timestamp), которое будет установлено для всех записей.
        """
        price_objects = [
            Price(
                ticker=ticker, 
                price=price, 
                time=time
            )
            for ticker, price in prices.items()
        ]

        self.session.add_all(price_objects)

        await self.session.commit()

        for obj in price_objects:
            await redis_client.set(
                f"latest:{obj.ticker}",
                json.dumps({
                    "id": obj.id,
                    "ticker": obj.ticker,
                    "price": obj.price,
                    "time": obj.time
                }),
                ex=60
            )
