from pathlib import Path

BASE_DIR = Path(__file__).resolve()    # Should be .../Game_Completionist_Archive/
DB_PATH = BASE_DIR / "data" / "archive.db"
SCHEMA_PATH = BASE_DIR / "src" / "game_archive" / "database" / "schema.sql"