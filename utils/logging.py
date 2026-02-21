import logging
import os
from datetime import datetime

def get_logger():
    os.makedirs("reports", exist_ok=True)
    log_file = f"reports/test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    logger = logging.getLogger("API")
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        file_handler = logging.FileHandler(log_file, mode="a")
        file_formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
        console_handler = logging.StreamHandler()
        console_formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
        console_handler.setFormatter(console_formatter)
        logger.addHandler(console_handler)
    return logger