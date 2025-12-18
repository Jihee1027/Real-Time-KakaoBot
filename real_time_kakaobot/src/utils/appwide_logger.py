import logging
import json
import os
from datetime import datetime
from pathlib import Path
from src.exceptions.exception import AppwideLoggerException


# ---------- CONFIG LOADER ----------

def load_config(config_path: str = None) -> dict:
    """Load logger configuration from JSON file."""
    if config_path is None:
        # Calculate absolute path to config file based on this module's location
        current_file = Path(__file__).resolve()
        project_root = current_file.parent.parent.parent  # Go up from src/utils/ to project root
        config_path = project_root / "src" / "config" / "appwide_config.json"
    
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError as e:
        raise AppwideLoggerException(f"Logger config not found: {config_path}") from e
    except json.JSONDecodeError as e:
        raise AppwideLoggerException(f"Invalid JSON in logger config: {config_path}") from e


# ---------- HANDLER CREATORS ----------

def create_console_handler() -> logging.Handler:
    """Create and return a console handler."""
    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(name)s.%(funcName)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)
    return handler


def create_file_handler(base_log_dir: str) -> logging.Handler:
    """
    Create and return a file handler that saves logs into:
    logs/YYYY-MM-DD/HH-logs.txt
    """
    # Ensure we use absolute path for log directory
    if not Path(base_log_dir).is_absolute():
        current_file = Path(__file__).resolve()
        project_root = current_file.parent.parent.parent
        base_log_dir = project_root / base_log_dir
    
    now = datetime.now()
    day_dir = Path(base_log_dir) / now.strftime("%Y-%m-%d")
    day_dir.mkdir(parents=True, exist_ok=True)

    file_path = day_dir / f"{now.strftime('%H')}-logs.txt"

    handler = logging.FileHandler(file_path, encoding="utf-8", mode="a")
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(name)s.%(funcName)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    handler.setFormatter(formatter)
    return handler


# ---------- MAIN LOGGER CREATOR ----------

def get_logger(name: str = __name__, config_path: str = None) -> logging.Logger:
    """Simple app-wide logger with toggle for verbose / debug logging."""
    try:
        config = load_config(config_path)

        save_to_file = config.get("save_logs_to_file", False)
        base_log_dir = config.get("log_base_dir", "logs")
        show_verbose = config.get("show_verbose_logs", False)

        # If verbose logs are disabled, bump log level to WARNING
        log_level_str = config.get("log_level", "INFO").upper()
        log_level = getattr(logging, log_level_str, logging.INFO)
        if not show_verbose and log_level < logging.WARNING:
            log_level = logging.WARNING  # suppress INFO/DEBUG in production

        logger = logging.getLogger(name)
        logger.setLevel(log_level)
        logger.propagate = False

        if logger.handlers:
            return logger

        # Console handler
        logger.addHandler(create_console_handler())

        # File handler
        if save_to_file:
            logger.addHandler(create_file_handler(base_log_dir))

        return logger

    except Exception as e:
        raise AppwideLoggerException(f"Failed to initialize logger: {e}") from e

