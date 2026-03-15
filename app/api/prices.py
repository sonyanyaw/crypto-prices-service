from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.price import PriceSchema
from app.db.session import get_db
from app.services.price_service import PriceService


router = APIRouter(prefix="/prices", tags=["prices"])


@router.get("/all", response_model=list[PriceSchema])
async def get_all_prices(
    ticker: str = Query(..., description="Тикер валюты (Например BTC_USD)"),
    db: AsyncSession = Depends(get_db)
):
    """
    Получение всех сохранённых данных по указанной валюте.
    """
    try:
        service = PriceService(db)
        prices = await service.get_all_prices(ticker)
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка базы данных при получении цен",
        ) from exc

    if not prices:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Данные по тикеру '{ticker.upper()}' не найдены",
        )

    return prices


@router.get(
    "/latest",
    response_model=PriceSchema,
    status_code=status.HTTP_200_OK,
)
async def get_latest_price(
    ticker: str = Query(..., description="Тикер валюты (Например BTC_USD)"),
    db: AsyncSession = Depends(get_db)
):
    """
    Получение последней цены валюты.
    """
    try:
        service = PriceService(db)
        price = await service.get_latest_price(ticker)
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка базы данных при получении последней цены",
        ) from exc

    if price is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Данные по тикеру '{ticker.upper()}' не найдены",
        )

    return price
 

@router.get(
    "/filtered_by_date",
    response_model=list[PriceSchema],
    status_code=status.HTTP_200_OK,
)
async def filtered_by_date(
    ticker: str = Query(..., description="Тикер валюты (Например BTC_USD)"),
    from_ts: int = Query(..., description="Начало диапазона UNIX timestamp"),
    to_ts: int = Query(..., description="Конец диапазона UNIX timestamp"),
    db: AsyncSession = Depends(get_db)
):
    """
    Получение цен валюты с фильтром по дате.
    Если from_ts и to_ts не заданы, вернутся все цены.
    """
    if from_ts > to_ts:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="from_ts должен быть меньше или равен to_ts",
        )
    
    service = PriceService(db)

    try:
        prices = await service.get_price_by_date(
            ticker,
            from_ts,
            to_ts,
        )
    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Ошибка базы данных при фильтрации цен",
        ) from exc

    if not prices:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Данные по тикеру '{ticker.upper()}' в заданном диапазоне не найдены",
        )

    return prices