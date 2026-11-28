import sqlite3
from contextlib import contextmanager
from config import DB_PATH, SCHEMA_PATH

def get_connection() -> sqlite3.Connection:
    """Returns database connection."""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)   # Ensure the data directory exists
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Allow accessing columns by name
    conn.execute("PRAGMA foreign_keys = ON")  # Enable foreign key constraints
    return conn

@contextmanager
def db_session():
    """Own implementation of a database session context manager.<br> Commits after success, rolls back on error."""
    conn = get_connection()
    try:
        yield conn
        conn.commit()   # Commit the transaction if everything went well
    except Exception:
        conn.rollback() # Rollback the transaction on error
        raise
    finally:
        conn.close()

def init_db() -> None:
    """Initializes the database by executing the schema SQL script."""
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    with db_session() as conn:
        conn.executescript(schema)