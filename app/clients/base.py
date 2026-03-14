from abc import ABC, abstractmethod
from typing import Dict


class Client(ABC):
    """
    Абстрактный базовый класс для клиента получения цен с внешних источников.
    """

    @abstractmethod
    async def fetch_prices(self) -> Dict[str, float]:
        """
        Асинхронно получить цены для всех поддерживаемых тикеров.
        :return: Словарь с тикерами и их ценами.
        """
        pass
