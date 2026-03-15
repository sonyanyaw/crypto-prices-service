from fastapi import FastAPI

from app.api import prices

app = FastAPI()

app.include_router(prices.router)