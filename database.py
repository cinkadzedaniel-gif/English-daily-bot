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
        CREATE TABLE IF NOT EXISTS premium_star_payments (
          payload TEXT PRIMARY KEY, user_id INTEGER NOT NULL, amount_stars INTEGER NOT NULL,
          status TEXT NOT NULL DEFAULT 'pending', charge_id TEXT UNIQUE,
          created_at TEXT NOT NULL, paid_at TEXT, expires_at TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_premium_star_payments_user_expiry
          ON premium_star_payments(user_id, expires_at);
        CREATE TABLE IF NOT EXISTS premium_terms_acceptances (
          user_id INTEGER NOT NULL, version TEXT NOT NULL, accepted_at TEXT NOT NULL,
          PRIMARY KEY(user_id, version)
        );
        CREATE TABLE IF NOT EXISTS free_premium_redemptions (
          code_hash TEXT NOT NULL, user_id INTEGER NOT NULL,
          granted_at TEXT NOT NULL, expires_at TEXT NOT NULL,
          PRIMARY KEY(code_hash, user_id)
        );
        CREATE INDEX IF NOT EXISTS idx_free_premium_expiry ON free_premium_redemptions(user_id, expires_at);
        UPDATE schema_version SET version=2;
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
        for table in ("attempts", "sessions", "review_items", "daily_goals", "daily_activity", "reminder_log", "premium_requests", "premium_subscriptions", "premium_star_payments", "premium_terms_acceptances", "free_premium_redemptions", "users", "test_results"):
            if table in existing:
                db.execute(f"DELETE FROM {table} WHERE user_id=?", (user_id,))


def premium_expiry(user_id: int) -> str | None:
    from datetime import datetime, timezone
    with connect() as db:
        row = db.execute("SELECT MAX(expires_at) expires_at FROM ("
                         "SELECT expires_at FROM premium_star_payments WHERE user_id=? AND status='paid' "
                         "UNION ALL SELECT expires_at FROM free_premium_redemptions WHERE user_id=?)", (user_id, user_id)).fetchone()
    expiry = row["expires_at"] if row else None
    if expiry and datetime.fromisoformat(expiry) > datetime.now(timezone.utc):
        return expiry
    return None


def redeem_free_premium(code: str, user_id: int, max_uses: int = 10, duration_days: int = 30) -> tuple[str, str | None]:
    """Redeem a shareable code once per user, with a global per-code limit."""
    import hashlib
    from datetime import datetime, timedelta, timezone
    code_hash = hashlib.sha256(code.strip().casefold().encode("utf-8")).hexdigest()
    now = datetime.now(timezone.utc)
    with connect() as db:
        db.execute("BEGIN IMMEDIATE")
        existing = db.execute("SELECT expires_at FROM free_premium_redemptions WHERE code_hash=? AND user_id=?",
                              (code_hash, user_id)).fetchone()
        if existing:
            return "already_used", existing["expires_at"]
        count = db.execute("SELECT COUNT(*) FROM free_premium_redemptions WHERE code_hash=?", (code_hash,)).fetchone()[0]
        if count >= max_uses:
            return "exhausted", None
        previous = db.execute("SELECT MAX(expires_at) FROM ("
                              "SELECT expires_at FROM premium_star_payments WHERE user_id=? AND status='paid' "
                              "UNION ALL SELECT expires_at FROM free_premium_redemptions WHERE user_id=?)",
                              (user_id, user_id)).fetchone()[0]
        start = max(now, datetime.fromisoformat(previous)) if previous else now
        expiry = (start + timedelta(days=duration_days)).isoformat()
        db.execute("INSERT INTO free_premium_redemptions(code_hash,user_id,granted_at,expires_at) VALUES(?,?,?,?)",
                   (code_hash, user_id, now.isoformat(), expiry))
        return "granted", expiry


def prepare_star_invoice(payload: str, user_id: int, amount_stars: int) -> None:
    from datetime import datetime, timezone
    with connect() as db:
        db.execute("INSERT INTO premium_star_payments(payload,user_id,amount_stars,status,created_at) VALUES(?,?,?,'pending',?)",
                   (payload, user_id, amount_stars, datetime.now(timezone.utc).isoformat()))


def accept_premium_terms(user_id: int, version: str) -> None:
    from datetime import datetime, timezone
    with connect() as db:
        db.execute("INSERT OR IGNORE INTO premium_terms_acceptances(user_id,version,accepted_at) VALUES(?,?,?)",
                   (user_id, version, datetime.now(timezone.utc).isoformat()))


def has_accepted_premium_terms(user_id: int, version: str) -> bool:
    with connect() as db:
        return db.execute("SELECT 1 FROM premium_terms_acceptances WHERE user_id=? AND version=?", (user_id, version)).fetchone() is not None


def star_invoice_is_valid(payload: str, user_id: int, amount_stars: int) -> bool:
    with connect() as db:
        row = db.execute("SELECT 1 FROM premium_star_payments WHERE payload=? AND user_id=? AND amount_stars=? AND status='pending'",
                         (payload, user_id, amount_stars)).fetchone()
    return row is not None


def record_star_payment(payload: str, user_id: int, amount_stars: int, charge_id: str, duration_days: int = 30) -> bool:
    """Idempotently record a verified Stars payment and grant its entitlement."""
    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone.utc)
    with connect() as db:
        row = db.execute("SELECT * FROM premium_star_payments WHERE payload=? AND user_id=? AND amount_stars=? AND status='pending'",
                         (payload, user_id, amount_stars)).fetchone()
        if not row:
            return False
        previous = db.execute("SELECT MAX(expires_at) FROM premium_star_payments WHERE user_id=? AND status='paid'", (user_id,)).fetchone()[0]
        active = max((datetime.fromisoformat(x) for x in (previous,) if x), default=now)
        start = max(now, active)
        expiry = (start + timedelta(days=duration_days)).isoformat()
        cur = db.execute("UPDATE premium_star_payments SET status='paid',charge_id=?,paid_at=?,expires_at=? "
                         "WHERE payload=? AND status='pending'", (charge_id, now.isoformat(), expiry, payload))
        return cur.rowcount == 1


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
