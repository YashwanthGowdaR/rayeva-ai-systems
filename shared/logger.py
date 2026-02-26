import logging
import json
import os
from datetime import datetime, timezone

# Ensure logs directory exists
os.makedirs("logs", exist_ok=True)


def get_module_logger(module_name: str) -> logging.Logger:
    """
    Returns a logger for the given module name.
    Logs are written to logs/{module_name}.log and also to console.
    """
    logger = logging.getLogger(module_name)

    if logger.handlers:
        return logger  # already configured

    logger.setLevel(logging.DEBUG)

    # File handler — writes to logs/<module_name>.log
    file_handler = logging.FileHandler(
        f"logs/{module_name}.log", encoding="utf-8"
    )
    file_handler.setLevel(logging.DEBUG)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)

    # Formatter
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger


def log_ai_interaction(
    logger: logging.Logger,
    product_name: str,
    prompt: str,
    raw_response: str,
    parsed_output: dict,
    status: str = "success"
):
    """
    Logs a full AI prompt + response interaction.
    """
    log_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "product_name": product_name,
        "status": status,
        "prompt_sent": prompt,
        "raw_response": raw_response,
        "parsed_output": parsed_output
    }
    logger.info("AI Interaction:\n" + json.dumps(log_entry, indent=2))
