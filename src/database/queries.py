import sqlite3
from database.connection import get_connection, db_session
from config import GamesOrderBy, AchievementCategoriesOrderBy, AchievementsOrderBy

def get_all_games(order_by: GamesOrderBy = GamesOrderBy.NAME, descending: bool = True) -> list[sqlite3.Row]:
    """Fetches all games from the database."""

    column = order_by.value
    direction = "DESC" if descending else "ASC"

    # Extra ORDER BY column, for consistent output
    next_column = ("Games.Name, Games.GameID" 
                   if column != GamesOrderBy.NAME.value 
                   else "Games.GameID")

    with db_session() as conn:
        return conn.execute(
            f"""
            SELECT
                Games.GameID,
                Games.Name,
                Games.ThumbnailUrl,
                COALESCE(A.Completion, 0) AS Completion,
                COALESCE(S.PlayTime, 0) AS PlayTime
            FROM Games
            LEFT JOIN (
                SELECT GameID, (1.0 * SUM(Completed) / COUNT(Completed)) AS Completion
                FROM Achievements
                GROUP BY GameID
            ) AS A ON A.GameID = Games.GameID
            LEFT JOIN (
                SELECT GameID, SUM(Duration) AS PlayTime
                FROM Sessions
                GROUP BY GameID
            ) AS S ON S.GameID = Games.GameID
            ORDER BY {column} {direction}, {next_column}
            """
        ).fetchall()

def get_game_by_id(game_id: int) -> sqlite3.Row | None:
    """Fetches a game by its ID."""
    with db_session() as conn:
        return conn.execute(
            """
            SELECT
                Games.GameID,
                Games.Name,
                Games.ThumbnailUrl,
                Games.ReleaseDate,
                COALESCE(A.Completion, 0) AS Completion,
                COALESCE(S.PlayTime, 0) AS PlayTime
            FROM Games
            LEFT JOIN (
                SELECT GameID, (1.0 * SUM(Completed) / COUNT(Completed)) AS Completion
                FROM Achievements
                GROUP BY GameID
            ) AS A ON A.GameID = Games.GameID
            LEFT JOIN (
                SELECT GameID, SUM(Duration) AS PlayTime
                FROM Sessions
                GROUP BY GameID
            ) AS S ON S.GameID = Games.GameID
            WHERE Games.GameID = ?
            """, (game_id,)
        ).fetchone()

def get_achievements_categories_by_game_id(game_id: int, order_by: AchievementCategoriesOrderBy = AchievementCategoriesOrderBy.NAME, 
                                           descending: bool = True) -> list[sqlite3.Row]:
    """Fetches all achievements categories by the given GameID"""
    column = order_by.value
    direction = "DESC" if descending else "ASC"

    # Extra ORDER BY column, for consistent output
    next_column = ("AchievementCategories.Name, AchievementCategories.AchievementCategoryID" 
                   if column != AchievementCategoriesOrderBy.NAME.value 
                   else "AchievementCategories.AchievementCategoryID") 

    with db_session() as conn:
        return conn.execute(
            f"""
            SELECT
                AchievementCategories.AchievementCategoryID,
                AchievementCategories.Name,
                AchievementCategories.Colour,
                COALESCE(1.0 * SUM(Achievements.Completed) / COUNT(Achievements.Completed)) AS Completion
            FROM AchievementCategories
            LEFT JOIN Achievements
            ON Achievements.AchievementCategoryID = AchievementCategories.AchievementCategoryID
            WHERE AchievementCategories.GameID = ?
            GROUP BY 
                AchievementCategories.AchievementCategoryID, 
                AchievementCategories.Name, 
                AchievementCategories.Colour
            ORDER BY {column} {direction}, {next_column}
            """, (game_id,)
        ).fetchall()

def get_achievements_by_achievement_category_id(achievement_category_id: int, order_by: AchievementsOrderBy = AchievementsOrderBy.NAME,
                                             descending: bool = True) -> list[sqlite3.Row]:
    """Fetches all achievements by the given AchievementCategoriesID"""
    column = order_by.value
    direction = "DESC" if descending else "ASC"

    # Extra ORDER BY column, for consistent output
    next_column = ("Achievements.Name, Achievements.AchievementID" 
                   if column != AchievementsOrderBy.NAME.value 
                   else "Achievements.AchievementID") 

    with db_session() as conn:
        return conn.execute(
            f"""
            SELECT
                Achievements.AchievementID,
                Achievements.IconUrl,
                Achievements.Name,
                Achievements.Description,
                Achievements.Completed,
                (
                    SELECT 1.0 * SUM(AchievementSteps.Completed) / COUNT(AchievementSteps.Completed)
                    FROM AchievementSteps
                    WHERE AchievementSteps.AchievementID = Achievements.AchievementID
                ) AS StepsCompletion
            FROM Achievements
            WHERE Achievements.AchievementCategoryID = ?
            ORDER BY {column} {direction}, {next_column}
            """, (achievement_category_id,)
        ).fetchall()

def get_achievement_steps_by_achivement_id(achievement_id: int) -> list[sqlite3.Row]:
    """Fetches all achievement steps by the given AchievementID"""
    with db_session() as conn:
        return conn.execute(
            """
            SELECT
                AchievementSteps.AchievementStepID,
                AchievementSteps.OrdinalNumber,
                AchievementSteps.Name
            FROM AchievementSteps
            WHERE AchievementSteps.AchievementID = ?
            ORDER BY AchievementSteps.OrdinalNumber
            """, (achievement_id,)
        ).fetchall()
    