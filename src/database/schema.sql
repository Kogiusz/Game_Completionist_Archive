PRAGMA foreign_keys = ON;

-- Games
CREATE TABLE IF NOT EXISTS Games (
    GameID          INTEGER PRIMARY KEY AUTOINCREMENT,
    Name            TEXT NOT NULL,
    ThumbnailUrl    TEXT,
    ReleaseDate     TEXT              -- format ISO: 'YYYY-MM-DD'
);

-- Achievement Categories
CREATE TABLE IF NOT EXISTS AchievementCategories (
    AchievementCategoryID   INTEGER PRIMARY KEY AUTOINCREMENT,
    GameID          INTEGER NOT NULL,
    Name            TEXT NOT NULL CHECK (LENGTH(TRIM(Name)) > 0),
    Colour          TEXT NOT NULL DEFAULT '#1A9FFF'
        CHECK (Colour GLOB '#[0-9A-Fa-f][0-9A-Fa-f][0-9A-Fa-f][0-9A-Fa-f][0-9A-Fa-f][0-9A-Fa-f]'), -- HEX colour code in format '#RRGGBB'
    FOREIGN KEY (GameID) REFERENCES Games(GameID) ON DELETE CASCADE
);

-- Achievements
CREATE TABLE IF NOT EXISTS Achievements (
    AchievementID   INTEGER PRIMARY KEY AUTOINCREMENT,
    GameID          INTEGER NOT NULL,
    IconUrl         TEXT,
    Name            TEXT NOT NULL CHECK (LENGTH(TRIM(Name)) > 0),
    AchievementCategoryID    INTEGER,
    Description     TEXT,
    Completed       INTEGER NOT NULL DEFAULT 0 CHECK (Completed IN (0, 1)), -- 0 = false, 1 = true
    FOREIGN KEY (GameID) REFERENCES Games(GameID) ON DELETE CASCADE,
    FOREIGN KEY (AchievementCategoryID) REFERENCES AchievementCategories(AchievementCategoryID) ON DELETE SET NULL
);

-- Achievement Steps
CREATE TABLE IF NOT EXISTS AchievementSteps (
    AchievementStepID   INTEGER PRIMARY KEY AUTOINCREMENT,
    AchievementID       INTEGER NOT NULL,
    Name                TEXT NOT NULL,
    OrdinalNumber       INTEGER NOT NULL DEFAULT -1, -- -1 = not set
    Completed           INTEGER NOT NULL DEFAULT 0 CHECK (Completed IN (0, 1)), -- 0 = false, 1 = true
    FOREIGN KEY (AchievementID) REFERENCES Achievements(AchievementID) ON DELETE CASCADE
);

-- Autoincrement OrdinalNumber for AchievementSteps
CREATE TRIGGER autoincrement_achievement_step_ordinal_number
    AFTER INSERT ON AchievementSteps
    WHEN NEW.OrdinalNumber = -1
    BEGIN
        UPDATE AchievementSteps
        SET OrdinalNumber = (
            SELECT COALESCE(MAX(OrdinalNumber), 0) + 1 FROM AchievementSteps
            WHERE AchievementID = NEW.AchievementID
        )
        WHERE AchievementStepID = NEW.AchievementStepID;
    END;

-- Decrement OrdinalNumber for AchievementSteps after deletion
CREATE TRIGGER autoincrement_achievement_step_ordinal_number_on_delete
    AFTER DELETE ON AchievementSteps
    BEGIN
        UPDATE AchievementSteps
        SET OrdinalNumber = OrdinalNumber - 1
        WHERE AchievementID = OLD.AchievementID AND OrdinalNumber > OLD.OrdinalNumber;
    END;

CREATE TRIGGER autoincrement_achievement_step_ordinal_number_on_update
    AFTER UPDATE OF OrdinalNumber ON AchievementSteps
    WHEN NEW.OrdinalNumber != OLD.OrdinalNumber
    BEGIN
        -- Decrement OrdinalNumber for steps between OLD and NEW OrdinalNumber
        UPDATE AchievementSteps
        SET OrdinalNumber = OrdinalNumber - 1
        WHERE AchievementID = OLD.AchievementID AND OrdinalNumber > OLD.OrdinalNumber AND OrdinalNumber <= NEW.OrdinalNumber;

        -- Increment OrdinalNumber for steps between NEW and OLD OrdinalNumber
        UPDATE AchievementSteps
        SET OrdinalNumber = OrdinalNumber + 1
        WHERE AchievementID = OLD.AchievementID AND OrdinalNumber >= NEW.OrdinalNumber AND OrdinalNumber < OLD.OrdinalNumber;
    END;

CREATE TRIGGER completed_achievement_steps_trigger
    AFTER UPDATE OF Completed ON AchievementSteps
    WHEN NEW.Completed != OLD.Completed
    BEGIN
        -- If all steps are completed, mark the achievement as completed
        UPDATE Achievements
        SET Completed = 1
        WHERE AchievementID = NEW.AchievementID AND NOT EXISTS (
            SELECT 1 FROM AchievementSteps
            WHERE AchievementID = NEW.AchievementID AND Completed = 0
        );

        -- If any step is not completed, mark the achievement as not completed
        UPDATE Achievements
        SET Completed = 0
        WHERE AchievementID = NEW.AchievementID AND EXISTS (
            SELECT 1 FROM AchievementSteps
            WHERE AchievementID = NEW.AchievementID AND Completed = 0
        );
    END;

-- Notes
CREATE TABLE IF NOT EXISTS Notes (
    NoteID          INTEGER PRIMARY KEY AUTOINCREMENT,
    GameID          INTEGER NOT NULL,
    AchievementID   INTEGER,
    Name            TEXT NOT NULL DEFAULT 'New Note' CHECK (LENGTH(TRIM(Name)) > 0),
    Content         TEXT NOT NULL,
    CreatedAt       TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (GameID) REFERENCES Games(GameID) ON DELETE CASCADE,
    FOREIGN KEY (AchievementID) REFERENCES Achievements(AchievementID) ON DELETE SET NULL
);

-- Sessions
CREATE TABLE IF NOT EXISTS Sessions (
    SessionID       INTEGER PRIMARY KEY AUTOINCREMENT,
    GameID          INTEGER NOT NULL,
    Date            TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    Duration        INTEGER NOT NULL CHECK (Duration > 0),
    FOREIGN KEY (GameID) REFERENCES Games(GameID) ON DELETE CASCADE
);

-- Genres
CREATE TABLE IF NOT EXISTS Genres (
    GenreID     INTEGER PRIMARY KEY AUTOINCREMENT,
    Name        TEXT NOT NULL CHECK (LENGTH(TRIM(Name)) > 0)
);

-- Game genres
CREATE TABLE IF NOT EXISTS GameGenres (
    GenreID     INTEGER NOT NULL,
    GameID      INTEGER NOT NULL,
    FOREIGN KEY (GameID) REFERENCES Games(GameID) ON DELETE CASCADE,
    FOREIGN KEY (GenreID) REFERENCES Genres(GenreID) ON DELETE CASCADE
);

-- Studios
CREATE TABLE IF NOT EXISTS Studios (
    StudioID    INTEGER PRIMARY KEY AUTOINCREMENT,
    Name        TEXT NOT NULL CHECK (LENGTH(TRIM(Name)) > 0)
);

-- Developers
CREATE TABLE IF NOT EXISTS Developers (
    StudioID    INTEGER,
    GameID      INTEGER,
    PRIMARY KEY (StudioID, GameID),
    FOREIGN KEY (StudioID) REFERENCES Studios(StudioID) ON DELETE CASCADE,
    FOREIGN KEY (GameID) REFERENCES Games(GameID) ON DELETE CASCADE
);

-- Publishers
CREATE TABLE IF NOT EXISTS Publishers (
    StudioID    INTEGER,
    GameID      INTEGER,
    PRIMARY KEY (StudioID, GameID),
    FOREIGN KEY (StudioID) REFERENCES Studios(StudioID) ON DELETE CASCADE,
    FOREIGN KEY (GameID) REFERENCES Games(GameID) ON DELETE CASCADE
);