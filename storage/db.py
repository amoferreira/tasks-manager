from __future__ import annotations

import sys
from pathlib import Path

from tinydb import TinyDB

APP_NAME = "TaskTicketManager"


def _get_data_dir() -> Path:
    match sys.platform:
        case "win32":
            base = Path.home() / "AppData" / "Local"
        case "darwin":
            base = Path.home() / "Library" / "Application Support"
        case _:
            base = Path.home() / ".local" / "share"
    data_dir = base / APP_NAME
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir


def get_db() -> TinyDB:
    db_path = _get_data_dir() / "db.json"
    return TinyDB(db_path)
