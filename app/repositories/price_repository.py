from sqlalchemy.ext.asyncio import AsyncSession

from sqlalchemy import select
from app.db.models.price import Price


class PriceRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    def get_all_by_ticker(self, ticker: str):
   
        result = self.session.execute(
            select(Price)
            .where(Price.ticker == ticker)
            .order_by(Price.time.asc())
        )

        return result.scalars().all()


    def get_latest(self, ticker: str):

        result = self.session.execute(
            select(Price)
            .where(Price.ticker == ticker)
            .order_by(Price.time.desc())
            .limit(1)
        )
        return result.scalars().first()
    

    async def get_by_date(self, ticker: str, from_ts: int, to_ts: int):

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
