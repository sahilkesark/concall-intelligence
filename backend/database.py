
import sqlite3
import json
from pathlib import Path

DB_PATH = Path("data/concall.db")


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS summaries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT UNIQUE NOT NULL,
                company TEXT,
                quarter TEXT,
                call_date TEXT,
                summary TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def is_processed(filename):
    with connect() as conn:
        result = conn.execute(
            "SELECT id FROM summaries WHERE filename = ?",
            (filename,)
        ).fetchone()

        return result is not None


def save_to_db(filename, summary):
    with connect() as conn:
        conn.execute("""
            INSERT OR IGNORE INTO summaries
            (filename, company, quarter, call_date, summary)
            VALUES (?, ?, ?, ?, ?)
        """, (
            filename,
            summary.get("company"),
            summary.get("quarter"),
            summary.get("call_date"),
            json.dumps(summary)
        ))


def get_summaries():
    with connect() as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute(
            "SELECT * FROM summaries ORDER BY id DESC"
        ).fetchall()

        results = []

        for row in rows:
            item = dict(row)
            item["summary"] = json.loads(item["summary"])
            results.append(item)

        return results


if __name__ == "__main__":
    init_db()

    for path in Path("data/summaries").glob("*.json"):
        summary = json.loads(path.read_text(encoding="utf-8"))
        save_to_db(path.stem, summary)

    print("Database initialized")
    print("Total summaries:", len(get_summaries()))
