"""
SmartQueue - Database Module
Handles all SQLite storage operations for token management.
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = "smartqueue.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize the database and create tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token_number TEXT NOT NULL UNIQUE,
            user_name TEXT NOT NULL,
            purpose TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'waiting',  -- waiting | serving | completed | skipped
            created_at TEXT NOT NULL,
            served_at TEXT,
            date TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS counters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            counter_number INTEGER NOT NULL,
            current_token TEXT,
            is_active INTEGER DEFAULT 1
        )
    """)

    # Insert default counter if not exists
    cursor.execute("SELECT COUNT(*) FROM counters")
    if cursor.fetchone()[0] == 0:
        cursor.execute("INSERT INTO counters (counter_number, current_token, is_active) VALUES (1, NULL, 1)")

    conn.commit()
    conn.close()


# ─── Token Operations ──────────────────────────────────────────────────────────

def generate_token_number():
    """Generate a unique token like A001, A002, ..."""
    conn = get_connection()
    cursor = conn.cursor()
    today = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("SELECT COUNT(*) as cnt FROM tokens WHERE date = ?", (today,))
    count = cursor.fetchone()["cnt"]
    conn.close()
    return f"A{str(count + 1).zfill(3)}"


def add_token(user_name: str, purpose: str) -> dict:
    """Add a new token to the queue."""
    conn = get_connection()
    cursor = conn.cursor()
    token_number = generate_token_number()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    today = datetime.now().strftime("%Y-%m-%d")

    cursor.execute("""
        INSERT INTO tokens (token_number, user_name, purpose, status, created_at, date)
        VALUES (?, ?, ?, 'waiting', ?, ?)
    """, (token_number, user_name, purpose, now, today))

    conn.commit()

    # Find position in queue
    cursor.execute("""
        SELECT COUNT(*) as pos FROM tokens
        WHERE status = 'waiting' AND date = ? AND id <= (
            SELECT id FROM tokens WHERE token_number = ?
        )
    """, (today, token_number))
    position = cursor.fetchone()["pos"]
    conn.close()

    return {"token_number": token_number, "position": position}


def get_queue(date=None):
    """Get all waiting tokens for a date."""
    conn = get_connection()
    cursor = conn.cursor()
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("""
        SELECT * FROM tokens WHERE status = 'waiting' AND date = ?
        ORDER BY id ASC
    """, (date,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def get_current_token():
    """Get the token currently being served."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT current_token FROM counters WHERE counter_number = 1")
    row = cursor.fetchone()
    conn.close()
    return row["current_token"] if row else None


def get_token_details(token_number: str) -> dict | None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tokens WHERE token_number = ?", (token_number,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def call_next_token() -> dict | None:
    """Admin calls next token from queue."""
    conn = get_connection()
    cursor = conn.cursor()
    today = datetime.now().strftime("%Y-%m-%d")

    # Mark current serving token as completed
    cursor.execute("""
        UPDATE tokens SET status = 'completed', served_at = ?
        WHERE status = 'serving'
    """, (datetime.now().strftime("%Y-%m-%d %H:%M:%S"),))

    # Get next waiting token
    cursor.execute("""
        SELECT * FROM tokens WHERE status = 'waiting' AND date = ?
        ORDER BY id ASC LIMIT 1
    """, (today,))
    next_token = cursor.fetchone()

    if next_token:
        token_number = next_token["token_number"]
        cursor.execute("UPDATE tokens SET status = 'serving' WHERE token_number = ?", (token_number,))
        cursor.execute("UPDATE counters SET current_token = ? WHERE counter_number = 1", (token_number,))
        conn.commit()
        conn.close()
        return dict(next_token)
    else:
        cursor.execute("UPDATE counters SET current_token = NULL WHERE counter_number = 1")
        conn.commit()
        conn.close()
        return None


def skip_token():
    """Admin skips current token."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE tokens SET status = 'skipped'
        WHERE status = 'serving'
    """)
    cursor.execute("UPDATE counters SET current_token = NULL WHERE counter_number = 1")
    conn.commit()
    conn.close()


def get_token_position(token_number: str) -> int:
    """Get current position of a token in waiting queue."""
    conn = get_connection()
    cursor = conn.cursor()
    today = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("""
        SELECT COUNT(*) as pos FROM tokens
        WHERE status = 'waiting' AND date = ? AND id <= (
            SELECT id FROM tokens WHERE token_number = ?
        )
    """, (today, token_number))
    row = cursor.fetchone()
    conn.close()
    return row["pos"] if row else 0


# ─── Analytics ─────────────────────────────────────────────────────────────────

def get_daily_stats(date=None):
    """Get statistics for a given date."""
    conn = get_connection()
    cursor = conn.cursor()
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")

    cursor.execute("""
        SELECT
            COUNT(*) as total,
            SUM(CASE WHEN status='completed' THEN 1 ELSE 0 END) as completed,
            SUM(CASE WHEN status='waiting' THEN 1 ELSE 0 END) as waiting,
            SUM(CASE WHEN status='serving' THEN 1 ELSE 0 END) as serving,
            SUM(CASE WHEN status='skipped' THEN 1 ELSE 0 END) as skipped
        FROM tokens WHERE date = ?
    """, (date,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else {"total": 0, "completed": 0, "waiting": 0, "serving": 0, "skipped": 0}


def get_weekly_stats():
    """Get token counts for last 7 days."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT date,
            COUNT(*) as total,
            SUM(CASE WHEN status='completed' THEN 1 ELSE 0 END) as completed
        FROM tokens
        GROUP BY date
        ORDER BY date DESC
        LIMIT 7
    """)
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def get_all_tokens_today():
    """Get all tokens for today for admin view."""
    conn = get_connection()
    cursor = conn.cursor()
    today = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("""
        SELECT * FROM tokens WHERE date = ? ORDER BY id ASC
    """, (today,))
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def reset_queue():
    """Reset today's queue (for testing)."""
    conn = get_connection()
    cursor = conn.cursor()
    today = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("DELETE FROM tokens WHERE date = ?", (today,))
    cursor.execute("UPDATE counters SET current_token = NULL")
    conn.commit()
    conn.close()