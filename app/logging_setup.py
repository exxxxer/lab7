"""Журнал событий в app.log и консоли."""
import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path


def setup_logging() -> None:
    path = Path(__file__).resolve().parent.parent / "app.log"
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    file_handler = RotatingFileHandler(path, maxBytes=1_000_000, backupCount=2, encoding="utf-8")
    console_handler = logging.StreamHandler(sys.stdout)
    for handler in (file_handler, console_handler):
        handler.setFormatter(formatter)
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    if not any(isinstance(handler, RotatingFileHandler) and getattr(handler, 'baseFilename', None) == str(path) for handler in root.handlers):
        root.addHandler(file_handler)
    if not any(getattr(handler, '_lab7_console', False) for handler in root.handlers):
        console_handler._lab7_console = True
        root.addHandler(console_handler)
