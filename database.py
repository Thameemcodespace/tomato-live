
import sqlite3

DATABASE_NAME = "tomato.db"


def get_connection():
    connection = sqlite3.connect(
        DATABASE_NAME,
        timeout=30
    )
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_connection()

    try:
        connection.executescript("""
        CREATE TABLE IF NOT EXISTS riders (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            capacity INTEGER NOT NULL,
            current_load INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS orders (
            id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL,
            restaurant_id TEXT NOT NULL,
            total REAL NOT NULL,
            restaurant_lat REAL NOT NULL,
            restaurant_lon REAL NOT NULL,
            status TEXT NOT NULL,
            rider_id TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (rider_id) REFERENCES riders(id)
        );
        """)

        columns = [
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(orders)"
            ).fetchall()
        ]

        if "customer_lat" not in columns:
            connection.execute("""
                ALTER TABLE orders
                ADD COLUMN customer_lat REAL NOT NULL DEFAULT 0
            """)

        if "customer_lon" not in columns:
            connection.execute("""
                ALTER TABLE orders
                ADD COLUMN customer_lon REAL NOT NULL DEFAULT 0
            """)

        connection.commit()

    finally:
        connection.close()
