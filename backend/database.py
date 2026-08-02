"""
Neon PostgreSQL connection + schema management.
Falls back to local SQLite automatically if DATABASE_URL isn't set, so the
app still runs end-to-end before you've provisioned Neon.
"""
import os
import sqlite3
import psycopg2
import psycopg2.extras
from dotenv import load_dotenv
from contextlib import contextmanager

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "").strip()
USE_SQLITE = not DATABASE_URL
SQLITE_PATH = os.path.join(os.path.dirname(__file__), "spamshield.db")


@contextmanager
def get_connection():
    if USE_SQLITE:
        conn = sqlite3.connect(SQLITE_PATH)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()
    else:
        conn = psycopg2.connect(DATABASE_URL, sslmode="require",
                                 cursor_factory=psycopg2.extras.RealDictCursor)
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()


def init_db():
    with get_connection() as conn:
        cur = conn.cursor()
        if USE_SQLITE:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS scans (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    subject_preview VARCHAR(255),
                    result VARCHAR(20),
                    confidence FLOAT,
                    model_used VARCHAR(50),
                    suspicious_words TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS false_positives (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    scan_id INTEGER,
                    reported_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (scan_id) REFERENCES scans(id)
                )
            """)
        else:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS scans (
                    id SERIAL PRIMARY KEY,
                    subject_preview VARCHAR(255),
                    result VARCHAR(20),
                    confidence FLOAT,
                    model_used VARCHAR(50),
                    suspicious_words TEXT,
                    created_at TIMESTAMP DEFAULT NOW()
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS false_positives (
                    id SERIAL PRIMARY KEY,
                    scan_id INTEGER REFERENCES scans(id),
                    reported_at TIMESTAMP DEFAULT NOW()
                )
            """)
        cur.close()


def insert_scan(subject_preview, result, confidence, model_used, suspicious_words):
    placeholder = "?" if USE_SQLITE else "%s"
    query = f"""
        INSERT INTO scans (subject_preview, result, confidence, model_used, suspicious_words)
        VALUES ({placeholder}, {placeholder}, {placeholder}, {placeholder}, {placeholder})
    """
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(query, (subject_preview, result, confidence, model_used, suspicious_words))
        scan_id = cur.lastrowid if USE_SQLITE else _get_last_id(cur)
        cur.close()
        return scan_id


def _get_last_id(cur):
    cur.execute("SELECT lastval()")
    return cur.fetchone()["lastval"]


def get_history(limit=100, result_filter=None):
    placeholder = "?" if USE_SQLITE else "%s"
    query = "SELECT * FROM scans"
    params = []
    if result_filter and result_filter.lower() != "all":
        query += f" WHERE result = {placeholder}"
        params.append(result_filter)
    query += " ORDER BY created_at DESC LIMIT " + str(int(limit))
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(query, params)
        rows = cur.fetchall()
        cur.close()
        return [dict(r) for r in rows]


def report_false_positive(scan_id):
    placeholder = "?" if USE_SQLITE else "%s"
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(f"INSERT INTO false_positives (scan_id) VALUES ({placeholder})", (scan_id,))
        cur.close()


def get_false_positive_queue():
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("""
            SELECT fp.id as fp_id, fp.reported_at, s.*
            FROM false_positives fp
            JOIN scans s ON s.id = fp.scan_id
            ORDER BY fp.reported_at DESC
        """)
        rows = cur.fetchall()
        cur.close()
        return [dict(r) for r in rows]
