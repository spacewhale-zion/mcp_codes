import sqlite3
from pathlib import Path

BASE_DIR= Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "mcp_database.db"

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection= sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection

def initialize_database():
    connection = get_connection()
    
    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                tags TEXT NOT NULL DEFAULT '[]',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
        """)
        
        connection.commit()
        
    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
    print(f"Database initialized at {DB_PATH}")        