from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.price_repository import PriceRepository


class PriceService:
    """
    Сервисный слой для работы с ценами.
    Обеспечивает бизнес-логику и взаимодействует с репозиторием для выполнения операций с данными.
    """
    def __init__(self, session: AsyncSession):
        """
        Инициализирует сервис с экземпляром репозитория.
        :param session: Асинхронная сессия SQLAlchemy для взаимодействия с БД.
        """
        self.repository = PriceRepository(session)

    async def get_all_prices(self, ticker: str):
        """
        Получает все цены для указанного тикера.
        :param ticker: Код тикера (например, 'BTC', 'ETH').
        :return: Список всех записей цен для тикера.
        """
        return await self.repository.get_all_by_ticker(ticker)

    async def get_latest_price(self, ticker: str):
        """
        Получает последнюю цену для указанного тикера.
        :param ticker: Код тикера (например, 'BTC', 'ETH').
        :return: Запись последней цены для тикера или None, если не найдено.
        """
        return await self.repository.get_latest(ticker)

    async def get_price_by_date(self, ticker: str, from_ts: int, to_ts: int):
        """
        Получает цены для указанного тикера в заданном диапазоне времени.
        :param ticker: Код тикера (например, 'BTC', 'ETH').
        :param from_ts: Начальное время (в формате UNIX timestamp).
        :param to_ts: Конечное время (в формате UNIX timestamp).
        :return: Список записей цен в указанном диапазоне времени.
        """
        return await self.repository.get_by_date(ticker, from_ts, to_ts)
    