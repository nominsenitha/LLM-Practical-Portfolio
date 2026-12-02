
import sqlite3
from pathlib import Path
from datetime import datetime


# SQLite database location
DB_PATH = Path(__file__).resolve().parent / "student_memory.db"


def initialize_database():
    """Create the memories table if it does not exist."""

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                memory_key TEXT NOT NULL UNIQUE,
                memory_value TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def save_memory(key: str, value: str):
    """Save or update a memory in SQLite."""

    initialize_database()

    timestamp = datetime.now().isoformat(
        timespec="seconds"
    )

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            """
            INSERT INTO memories (
                memory_key,
                memory_value,
                created_at
            )
            VALUES (?, ?, ?)
            ON CONFLICT(memory_key)
            DO UPDATE SET
                memory_value = excluded.memory_value,
                created_at = excluded.created_at
            """,
            (key, value, timestamp),
        )


def search_memory(key: str):
    """Retrieve a saved memory using its key."""

    initialize_database()

    with sqlite3.connect(DB_PATH) as connection:
        cursor = connection.execute(
            """
            SELECT memory_value
            FROM memories
            WHERE memory_key = ?
            """,
            (key,),
        )

        result = cursor.fetchone()

    return result[0] if result else None


if __name__ == "__main__":
    initialize_database()

    print("SQLite memory database initialized.")
    print("Current saved test memories:")

    for key in [
        "student_name",
        "favorite_subject",
        "favorite_color",
    ]:
        print(f"{key}: {search_memory(key)}")



