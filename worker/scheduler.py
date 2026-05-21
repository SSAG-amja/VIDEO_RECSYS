import logging
import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from app.core.config import get_settings
from app.core.logging import configure_logging
from worker.rec_pipeline import run_pipeline


logger = logging.getLogger(__name__)


def next_run_at(now: datetime, *, hour: int, minute: int) -> datetime:
    scheduled = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if scheduled <= now:
        scheduled += timedelta(days=1)
    return scheduled


def run_scheduler() -> None:
    settings = get_settings()
    timezone = ZoneInfo(settings.worker_schedule_timezone)
    logger.info(
        "worker scheduler started hour=%s minute=%s timezone=%s",
        settings.worker_schedule_hour,
        settings.worker_schedule_minute,
        settings.worker_schedule_timezone,
    )

    while True:
        now = datetime.now(timezone)
        scheduled_at = next_run_at(
            now,
            hour=settings.worker_schedule_hour,
            minute=settings.worker_schedule_minute,
        )
        sleep_seconds = max((scheduled_at - now).total_seconds(), 0)
        logger.info("next worker run scheduled_at=%s sleep_seconds=%s", scheduled_at.isoformat(), int(sleep_seconds))
        time.sleep(sleep_seconds)

        try:
            logger.info("scheduled worker run started")
            run_pipeline()
            logger.info("scheduled worker run finished")
        except Exception:
            logger.exception("scheduled worker run failed")


if __name__ == "__main__":
    configure_logging()
    run_scheduler()
