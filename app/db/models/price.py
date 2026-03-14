from decimal import Decimal
from sqlalchemy import BigInteger, Float, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.base import Base


class Price(Base):
    __tablename__ = "prices"
    
    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    ticker: Mapped[str] = mapped_column(String, index=True, nullable=False, comment="Тикер валюты")
    price: Mapped[Float] = mapped_column(Float, nullable=False, comment="Цена валюты")
    time: Mapped[int] = mapped_column(BigInteger, index=True, nullable=False, comment="Время в UNIX timestamp")