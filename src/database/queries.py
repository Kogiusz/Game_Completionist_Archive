import sqlite3
from database.connection import get_connection, db_session


def get_all_games() -> list[sqlite3.Row]:
    """Fetches all games from the database. <br> Ordered by name."""
    with db_session() as conn:
        return conn.execute(
            """
            SELECT GameID, Name, ThumbnailUrl FROM Games
                ORDER BY Name
            """
        ).fetchall()

def get_game_by_id(game_id: int) -> sqlite3.Row | None:
    """Fetches a game by its ID."""
    with db_session() as conn:
        return conn.execute(
            "SELECT GameID, Name, ThumbnailUrl, ReleaseDate FROM Games WHERE GameID = ?", (game_id,)
        ).fetchone()
    