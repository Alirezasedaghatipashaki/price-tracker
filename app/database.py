import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path("data/prices.db")


def get_connection() -> sqlite3.Connection:
    """Open a connection to the SQLite database."""
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    """Create tables if they don't exist yet."""
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS products (
                id   INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                url  TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS prices (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                price      REAL NOT NULL,
                scraped_at TEXT NOT NULL,
                FOREIGN KEY (product_id) REFERENCES products(id)
            );
            """
        )


def save_products(products: list[dict]) -> int:
    """Insert products (once) and add a new price row for each. Returns count."""
    now = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        for p in products:
            conn.execute(
                "INSERT OR IGNORE INTO products (name, url) VALUES (?, ?)",
                (p["name"], p["url"]),
            )
            product_id = conn.execute(
                "SELECT id FROM products WHERE url = ?", (p["url"],)
            ).fetchone()[0]
            conn.execute(
                "INSERT INTO prices (product_id, price, scraped_at) VALUES (?, ?, ?)",
                (product_id, p["price"], now),
            )
    return len(products)