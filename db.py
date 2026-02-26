import sqlite3

def connect_db():
    return sqlite3.connect("database.db")

def create_tables():
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS matches (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        team1 TEXT,
        team2 TEXT,
        venue TEXT,
        date TEXT,
        score TEXT,
        winner TEXT,
        video_link TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS players (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        team TEXT,
        position TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS highlights (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        match_id INTEGER,
        minute INTEGER,
        title TEXT,
        player TEXT,
        event_type TEXT,
        tags TEXT,
        score INTEGER,
        FOREIGN KEY (match_id) REFERENCES matches(id)
    )
    """)

    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_tables()