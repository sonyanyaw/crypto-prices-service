from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    TICKERS: dict[str, str] = {
        "BTC_USD": "btc_usd",
        "ETH_USD": "eth_usd",
    }

    DATABASE_URL: str
    DERIBIT_URL: str
    REDIS_BROKER_URL: str
    REDIS_BACKEND_URL: str


    model_config = SettingsConfigDict(
        env_file=".env",
        extra="allow",  
        case_sensitive=False  
    )


settings = Settings()
