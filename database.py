"""SQLite schema and persistence helpers for Easy English."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("test_results.db")


def connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db() -> None:
    """Create additive schema while retaining legacy test history."""
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS schema_version (version INTEGER NOT NULL);
        INSERT INTO schema_version(version) SELECT 1 WHERE NOT EXISTS (SELECT 1 FROM schema_version);
        CREATE TABLE IF NOT EXISTS users (
          user_id INTEGER PRIMARY KEY, name TEXT NOT NULL, goal TEXT NOT NULL,
          level TEXT NOT NULL DEFAULT 'A1', timezone TEXT NOT NULL DEFAULT 'Europe/Kyiv',
          created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sessions (
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, kind TEXT NOT NULL,
          started_at TEXT NOT NULL, finished_at TEXT, score INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS attempts (
          id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, exercise_id TEXT NOT NULL,
          session_id INTEGER, correct INTEGER NOT NULL, answered_at TEXT NOT NULL,
          time_ms INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS review_items (
          user_id INTEGER NOT NULL, exercise_id TEXT NOT NULL, box INTEGER NOT NULL DEFAULT 1,
          next_review_at TEXT NOT NULL, wrong_count INTEGER NOT NULL DEFAULT 1,
          last_answered_at TEXT NOT NULL, PRIMARY KEY(user_id, exercise_id)
        );
        CREATE TABLE IF NOT EXISTS daily_goals (
          user_id INTEGER PRIMARY KEY, minutes_per_day INTEGER NOT NULL DEFAULT 10,
          reminder_time TEXT, reminder_on INTEGER NOT NULL DEFAULT 0,
          last_reminder_date TEXT
        );
        CREATE TABLE IF NOT EXISTS daily_activity (
          user_id INTEGER NOT NULL, date TEXT NOT NULL, seconds INTEGER NOT NULL DEFAULT 0,
          PRIMARY KEY(user_id, date)
        );
        CREATE TABLE IF NOT EXISTS reminder_log (
          user_id INTEGER NOT NULL, date TEXT NOT NULL, PRIMARY KEY(user_id,date)
        );
        CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
        CREATE INDEX IF NOT EXISTS idx_attempts_user_time ON attempts(user_id, answered_at);
        CREATE INDEX IF NOT EXISTS idx_review_due ON review_items(user_id, next_review_at);
        """)


def save_profile(user_id: int, name: str, goal: str, level: str, minutes: int) -> None:
    from datetime import datetime, timezone
    with connect() as db:
        db.execute("INSERT INTO users(user_id,name,goal,level,created_at) VALUES(?,?,?,?,?) "
                   "ON CONFLICT(user_id) DO UPDATE SET name=excluded.name,goal=excluded.goal,level=excluded.level",
                   (user_id, name, goal, level, datetime.now(timezone.utc).isoformat()))
        db.execute("INSERT INTO daily_goals(user_id,minutes_per_day) VALUES(?,?) "
                   "ON CONFLICT(user_id) DO UPDATE SET minutes_per_day=excluded.minutes_per_day",
                   (user_id, minutes))


def profile(user_id: int):
    with connect() as db:
        return db.execute("SELECT u.*,d.minutes_per_day,d.reminder_on,d.reminder_time FROM users u "
                          "LEFT JOIN daily_goals d USING(user_id) WHERE u.user_id=?", (user_id,)).fetchone()


def delete_user(user_id: int) -> None:
    with connect() as db:
        existing={row["name"] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for table in ("attempts", "sessions", "review_items", "daily_goals", "daily_activity", "reminder_log", "users", "test_results"):
            if table in existing:
                db.execute(f"DELETE FROM {table} WHERE user_id=?", (user_id,))


def create_session(user_id: int, kind: str) -> int:
    from datetime import datetime, timezone
    with connect() as db:
        cur=db.execute("INSERT INTO sessions(user_id,kind,started_at) VALUES(?,?,?)", (user_id,kind,datetime.now(timezone.utc).isoformat()))
        return int(cur.lastrowid)


def record_attempt(user_id: int, exercise_id: str, session_id: int, correct: bool, seconds: int = 0) -> None:
    from datetime import datetime, timezone, timedelta
    now=datetime.now(timezone.utc)
    with connect() as db:
        db.execute("INSERT INTO attempts(user_id,exercise_id,session_id,correct,answered_at,time_ms) VALUES(?,?,?,?,?,?)",
                   (user_id,exercise_id,session_id,int(correct),now.isoformat(),seconds*1000))
        tzrow=db.execute("SELECT timezone FROM users WHERE user_id=?",(user_id,)).fetchone()
        from zoneinfo import ZoneInfo
        local_date=now.astimezone(ZoneInfo(tzrow[0] if tzrow else "Europe/Kyiv")).date().isoformat()
        db.execute("INSERT INTO daily_activity(user_id,date,seconds) VALUES(?,?,?) ON CONFLICT(user_id,date) DO UPDATE SET seconds=seconds+excluded.seconds",
                   (user_id,local_date,min(max(seconds,0),120)))
        if not correct:
            db.execute("INSERT INTO review_items(user_id,exercise_id,box,next_review_at,wrong_count,last_answered_at) VALUES(?,?,1,?,1,?) "
                       "ON CONFLICT(user_id,exercise_id) DO UPDATE SET box=1,next_review_at=excluded.next_review_at,wrong_count=wrong_count+1,last_answered_at=excluded.last_answered_at",
                       (user_id,exercise_id,now.isoformat(),now.isoformat()))
        else:
            row=db.execute("SELECT box FROM review_items WHERE user_id=? AND exercise_id=?",(user_id,exercise_id)).fetchone()
            if row:
                from services.learning import leitner_transition
                box,days=leitner_transition(row["box"],True)
                db.execute("UPDATE review_items SET box=?,next_review_at=?,last_answered_at=? WHERE user_id=? AND exercise_id=?",
                           (box,(now+timedelta(days=days)).isoformat(),now.isoformat(),user_id,exercise_id))


def finish_session(session_id: int, score: int) -> None:
    from datetime import datetime, timezone
    with connect() as db:
        db.execute("UPDATE sessions SET finished_at=?,score=? WHERE id=?",(datetime.now(timezone.utc).isoformat(),score,session_id))
