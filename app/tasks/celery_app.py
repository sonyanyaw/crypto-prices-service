from celery.schedules import crontab

from app.tasks.worker import celery_app

celery_app.conf.beat_schedule = {
    "fetch-prices-every-minute": {
        "task": "app.tasks.price_tasks.fetch_prices_task",
        "schedule": crontab(minute="*"),
    }
}
