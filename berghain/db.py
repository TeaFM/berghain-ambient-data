"""SQLite database for Berghain event and artist data."""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "berghain.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    conn = get_connection()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ra_url TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            date TEXT NOT NULL,
            attendance INTEGER
        );

        CREATE TABLE IF NOT EXISTS artists (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        );

        CREATE TABLE IF NOT EXISTS performances (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_id INTEGER NOT NULL REFERENCES events(id),
            artist_id INTEGER NOT NULL REFERENCES artists(id),
            UNIQUE(event_id, artist_id)
        );

        CREATE INDEX IF NOT EXISTS idx_events_date ON events(date);
        CREATE INDEX IF NOT EXISTS idx_artists_name ON artists(name);
    """)
    conn.commit()
    conn.close()


def upsert_event(conn: sqlite3.Connection, ra_url: str, name: str, date: str, attendance: int | None) -> int:
    conn.execute(
        "INSERT INTO events (ra_url, name, date, attendance) VALUES (?, ?, ?, ?) "
        "ON CONFLICT(ra_url) DO UPDATE SET name=excluded.name, date=excluded.date, attendance=excluded.attendance",
        (ra_url, name, date, attendance),
    )
    row = conn.execute("SELECT id FROM events WHERE ra_url = ?", (ra_url,)).fetchone()
    return row[0]


def upsert_artist(conn: sqlite3.Connection, name: str) -> int:
    conn.execute(
        "INSERT INTO artists (name) VALUES (?) ON CONFLICT(name) DO NOTHING",
        (name,),
    )
    row = conn.execute("SELECT id FROM artists WHERE name = ?", (name,)).fetchone()
    return row[0]


def link_performance(conn: sqlite3.Connection, event_id: int, artist_id: int):
    conn.execute(
        "INSERT INTO performances (event_id, artist_id) VALUES (?, ?) ON CONFLICT DO NOTHING",
        (event_id, artist_id),
    )
