import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent    # Should be .../Game_Completionist_Archive/
DB_PATH = BASE_DIR / "data" / "archive.db"
SCHEMA_PATH = BASE_DIR / "src" / "game_archive" / "database" / "schema.sql"

def get_connection() -> sqlite3.Connection:
    """Returns database connection"""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)   # Ensure the data directory exists
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Allow accessing columns by name
    conn.execute("PRAGMA foreign_keys = ON")  # Enable foreign key constraints
    return conn