import logging
import os
import sys
from logging.handlers import RotatingFileHandler

# Log Directory setup
LOGS_DIR = os.path.join(os.getcwd(), "logs")
os.makedirs(LOGS_DIR, exist_ok=True)

# Formatter
LOG_FORMATTER = logging.Formatter(
    "[%(asctime)s] [%(levelname)s] [%(name)s:%(lineno)d]: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)


def create_file_handler(filename: str, level=logging.INFO) -> RotatingFileHandler:
    filepath = os.path.join(LOGS_DIR, filename)
    handler = RotatingFileHandler(
        filepath, maxBytes=10 * 1024 * 1024, backupCount=5, encoding="utf-8"
    )
    handler.setFormatter(LOG_FORMATTER)
    handler.setLevel(level)
    return handler


# Stream Handler (Console)
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(LOG_FORMATTER)
console_handler.setLevel(logging.INFO)

# Error Handler (Global error log)
error_handler = create_file_handler("errors.log", level=logging.ERROR)


def get_custom_logger(name: str, log_filename: str) -> logging.Logger:
    """Utility to retrieve a specific named logger tied to dedicated log file."""
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)

    # Avoid adding duplicate handlers if logger already initialized
    if not logger.handlers:
        specific_handler = create_file_handler(log_filename)
        logger.addHandler(specific_handler)
        logger.addHandler(console_handler)
        logger.addHandler(error_handler)
        logger.propagate = False

    return logger


# Dedicated Loggers required by architecture
backend_logger = get_custom_logger("backend", "backend.log")
browser_logger = get_custom_logger("browser", "browser.log")
scraper_logger = get_custom_logger("scraper", "scraper.log")
error_logger = get_custom_logger("errors", "errors.log")
