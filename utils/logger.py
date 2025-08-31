import logging
from loguru import logger

def setup_logger():
    logger.add("logs/scraper.log", rotation="1 day", retention="7 days", level="INFO")
    logging.basicConfig(level=logging.INFO)
    logging.info("Logger initialized.")
