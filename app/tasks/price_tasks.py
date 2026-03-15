import asyncio
import time

from app.tasks.worker import celery_app
from app.db.session import AsyncSessionLocal
from app.clients.deribit import DeribitClient
from app.repositories.price_repository import PriceRepository


@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=10,
    retry_kwargs={"countdown": 10, "max_retries": 5},
)
def fetch_prices_task(self):
    """
    Задача Celery для асинхронного получения цен с биржи Deribit и сохранения их в БД.
    """
    
    async def run():

        prices = await DeribitClient().fetch_prices()

        async with AsyncSessionLocal() as session:

            repo = PriceRepository(session)

            await repo.save_prices(prices, int(time.time()))

    asyncio.run(run())