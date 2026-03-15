# Crypto Prices Service

Асинхронный backend-сервис для получения, хранения и предоставления цен криптовалют (BTC, ETH).

Сервис периодически получает цены с API Deribit, сохраняет их в PostgreSQL, кеширует последние значения в Redis и предоставляет REST API для доступа к данным.

---

# Архитектура

- **Celery Beat** - планировщик задач
- **Celery Worker** - фоновая обработка получения цен
- **PostgreSQL** - хранение данных
- **Redis** - кеш последних цен
- **FastAPI** - REST API

---

# Design decisions

### Использование Celery

Celery используется для периодического получения цен с биржи Deribit.  
Celery Beat запускает задачу каждую минуту, а Celery Worker выполняет HTTP-запросы к API и сохраняет данные в базу.

Это позволяет отделить фоновые задачи от API и обеспечивает масштабируемость.

### Использование Redis

Redis используется для кеширования последней цены валюты.  
Это позволяет уменьшить нагрузку на PostgreSQL при частых запросах к endpoint получения последней цены.

API сначала проверяет наличие данных в Redis, и только при отсутствии обращается к базе данных.

### Использование PostgreSQL

PostgreSQL используется как основная база данных для хранения исторических данных цен.

Выбран из-за:
- надежности
- хорошей интеграции с SQLAlchemy

### Асинхронная архитектура

FastAPI и SQLAlchemy используются в асинхронном режиме, что позволяет эффективно обрабатывать большое количество запросов.

Для HTTP-клиента используется aiohttp.

### Разделение на слои

Приложение разделено на несколько слоев:

- **Clients** — взаимодействие с внешними API
- **Repositories** — работа с базой данных
- **Services** — бизнес-логика
- **API routes** — HTTP endpoints

Это упрощает тестирование и поддержку кода.

---

# Используемые технологии

- Python 3.12
- FastAPI
- SQLAlchemy (async)
- PostgreSQL
- Redis
- Celery
- Docker
- aiohttp
- Pydantic

---

# Функциональность

- получение цен BTC и ETH
- асинхронная работа с БД
- кеширование последних цен в Redis
- периодическое обновление цен через Celery
- REST API для получения данных
- Docker-окружение

---

# API Endpoints

## Получить все цены для тикера

GET /prices/all?ticker=btc_usd

Пример ответа:

```json
[
  {
    "id": 1,
    "ticker": "BTC_USD",
    "price": "70761.31",
    "time": 1773526235
  },
  {
    "id": 3,
    "ticker": "BTC_USD",
    "price": "70758.48",
    "time": 1773527170
  },
  {
    "id": 5,
    "ticker": "BTC_USD",
    "price": "70733.88",
    "time": 1773528771
  }
]
```

## Получить последнюю цену

GET /prices/latest?ticker=BTC_USD

Пример ответа:

```json
{
  "id": 5,
  "ticker": "BTC_USD",
  "price": "70733.88",
  "time": 1773528771
}
```

## Получить цены за период

GET /prices/filtered_by_date?ticker=BTC_USD&from_ts=1773528170&to_ts=1773528840

```json
[
  {
    "id": 5,
    "ticker": "BTC_USD",
    "price": "70733.88",
    "time": 1773528771
  },
  {
    "id": 7,
    "ticker": "BTC_USD",
    "price": "70733.04",
    "time": 1773528780
  },
  {
    "id": 9,
    "ticker": "BTC_USD",
    "price": "70728.27",
    "time": 1773528840
  }
]
```

---

# Тестирование

Проект содержит unit-тесты для основных компонентов приложения.

Покрыты тестами:
- сервисный слой (`PriceService`)
- репозиторий (`PriceRepository`)
- работа с Redis cache
- работа с базой данных через SQLAlchemy

Используемые инструменты:

- pytest
- pytest-asyncio
- unittest.mock

## Запуск тестов

Если проект запущен через Docker:

```bash
docker compose run --rm app pytest tests/ -v
```

Локальный запуск:

```bash
pytest tests/ -v
```

## Структура тестов

```
tests/
├── test_price_service.py
└── test_price_repository.py
```

## Что тестируется

**PriceService**
- получение всех цен
- получение последней цены
- получение цены из Redis cache
- fallback к базе данных
- получение цен за диапазон времени

**PriceRepository**
- получение последней цены
- получение всех цен по тикеру
- получение цен по диапазону времени
- сохранение цен в БД
- кэширование цен в Redis

---

# Установка и запуск

## 1. Клонировать репозиторий

```bash
git clone https://gitlab.com/sonyanyaw/crypto-prices-service.git
cd crypto-prices-service
```

## 2. Создать .env

```env
DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/crypto_prices_db

DERIBIT_URL=https://test.deribit.com/api/v2/public/get_index_price

REDIS_BROKER_URL=redis://redis:6379/0
REDIS_BACKEND_URL=redis://redis:6379/1

POSTGRES_USER=postgres
POSTGRES_HOST=db
POSTGRES_PASSWORD=postgres
POSTGRES_DB=crypto_prices_db
```

## 3. Запустить Docker

```bash
docker-compose up --build
```

---

# Запускаемые сервисы

Контейнеры:
- app — FastAPI
- db — PostgreSQL
- redis — Redis
- celery_worker — Celery worker
- celery_beat — Celery scheduler

---

# Как работает обновление цен
1. Celery Beat запускает задачу каждую минуту
2. Celery Worker получает цены с Deribit API
3. Цены сохраняются в PostgreSQL
4. Последние цены кешируются в Redis
5. API сначала проверяет Redis, затем PostgreSQL

