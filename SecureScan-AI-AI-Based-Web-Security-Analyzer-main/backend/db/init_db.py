import logging
from db.database import db

logger = logging.getLogger(__name__)

async def init_db():
    logger.info("Initializing database indexes...")
    await db.scans.create_index("scan_id", unique=True)
    await db.reports.create_index("scan_id", unique=True)
    await db.chat_logs.create_index("scan_id")
    logger.info("Database initialization complete.")
