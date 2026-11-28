from pathlib import Path
from enum import Enum

BASE_DIR = Path(__file__).resolve()    # Should be .../Game_Completionist_Archive/
DB_PATH = BASE_DIR / "data" / "archive.db"
SCHEMA_PATH = BASE_DIR / "src" / "game_archive" / "database" / "schema.sql"

class GamesOrderBy(Enum):
    NAME = "Games.Name",
    PLAYTIME = "PlayTime",
    COMPLETION = "Completion"

class AchievementCategoriesOrderBy(Enum):
    NAME = "AchievementCategories.Name",
    COMPLETION = "Completion"

class AchievementsOrderBy(Enum):
    NAME = "Achievements.Name",
    COMPLETION = "Completion"