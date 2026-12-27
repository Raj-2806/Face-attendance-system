"""SQLite storage for attendance records."""
import sqlite3
from contextlib import closing
from datetime import datetime

DB_FILE = "attendance.db"


def _connect(path):
    connection = sqlite3.connect(path)
    connection.execute(
        "CREATE TABLE IF NOT EXISTS attendance ("
        "name TEXT NOT NULL, day TEXT NOT NULL, time TEXT NOT NULL, "
        "UNIQUE(name, day))")
    return connection


def mark(name, path=DB_FILE, now=None):
    """Record a person once per day. Returns True if a new record was added."""
    now = now or datetime.now()
    with closing(_connect(path)) as db, db:
        cursor = db.execute(
            "INSERT OR IGNORE INTO attendance VALUES (?, ?, ?)",
            (name, now.date().isoformat(), now.strftime("%H:%M:%S")))
        return cursor.rowcount == 1
