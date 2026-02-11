"""
Background job scheduler using APScheduler.

Runs ZeCore sync jobs on a configurable interval. Wired into the FastAPI
lifespan so jobs start/stop with the application.
"""

import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.db.session import async_session_factory
from app.integrations.zecore_sync import sync_purchase_orders, sync_suppliers

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


async def _run_sync() -> None:
    async with async_session_factory() as db:
        suppliers_synced = await sync_suppliers(db)
        pos_synced = await sync_purchase_orders(db)
        logger.info("ZeCore sync complete: %d suppliers, %d POs", suppliers_synced, pos_synced)


def start_scheduler() -> None:
    # Run every 30 minutes — adjust as needed
    scheduler.add_job(_run_sync, "interval", minutes=30, id="zecore_sync", replace_existing=True)
    scheduler.start()
    logger.info("Background scheduler started")


def stop_scheduler() -> None:
    scheduler.shutdown(wait=False)
    logger.info("Background scheduler stopped")
