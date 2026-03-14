from decimal import Decimal
from pydantic import BaseModel


class PriceSchema(BaseModel):
    id: int
    ticker: str
    price: Decimal
    time: int

    class Config:
        from_attributes = True
