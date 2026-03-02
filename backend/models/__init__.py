"""
Database abstraction layer.
Supports MySQL (production) and SQLite (testing/fallback).
Same conn.execute() / conn.commit() interface for both engines.
"""
import threading

_local = threading.local()
_config: dict = {}


# ---------------------------------------------------------------------------
# Thin wrapper so MySQL and SQLite share the same .execute() / .commit() API
# ---------------------------------------------------------------------------

class _Connection:
    """Wraps a raw DB connection and normalises the cursor API."""

    def __init__(self, raw_conn, engine: str):
        self._conn = raw_conn
        self._engine = engine

    def execute(self, sql: str, params: tuple = ()):
        if self._engine == "mysql":
            # MySQL uses %s placeholders; SQLite uses ?
            sql = sql.replace("?", "%s")
            cur = self._conn.cursor(dictionary=True)
            cur.execute(sql, params)
            return cur
        else:
            return self._conn.execute(sql, params)

    def commit(self):
        self._conn.commit()

    def close(self):
        self._conn.close()


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def init_db(config: dict):
    """Called once at app startup with the Flask app.config dict."""
    global _config
    _config = config


def get_conn() -> _Connection:
    """Return a per-thread DB connection (lazy-created)."""
    if not hasattr(_local, "conn") or _local.conn is None:
        engine = _config.get("DB_ENGINE", "sqlite")

        if engine == "mysql":
            import mysql.connector
            raw = mysql.connector.connect(
                host=_config["DB_HOST"],
                port=_config["DB_PORT"],
                user=_config["DB_USER"],
                password=_config["DB_PASSWORD"],
                database=_config["DB_NAME"],
                autocommit=False,
                charset="utf8mb4",
            )
        else:
            import sqlite3
            raw = sqlite3.connect(
                _config.get("DB_SQLITE_PATH", "flowleave.db"),
                check_same_thread=False,
            )
            raw.row_factory = sqlite3.Row
            raw.execute("PRAGMA foreign_keys = ON")

        _local.conn = _Connection(raw, engine)

    return _local.conn


def reset_conn():
    """Close and drop the per-thread connection (used in tests)."""
    if hasattr(_local, "conn") and _local.conn:
        try:
            _local.conn.close()
        except Exception:
            pass
    _local.conn = None


def create_tables():
    """Create schema if not already present. Works for both engines."""
    conn = get_conn()
    engine = _config.get("DB_ENGINE", "sqlite")

    if engine == "mysql":
        # MySQL-compatible DDL
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id       INT AUTO_INCREMENT PRIMARY KEY,
                name     VARCHAR(120) NOT NULL,
                email    VARCHAR(254) NOT NULL UNIQUE,
                password_hash VARCHAR(255) NOT NULL,
                role     ENUM('EMPLOYEE','MANAGER') NOT NULL DEFAULT 'EMPLOYEE',
                leave_balance INT NOT NULL DEFAULT 20,
                CHECK (leave_balance >= 0)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS leaves (
                id         INT AUTO_INCREMENT PRIMARY KEY,
                user_id    INT NOT NULL,
                start_date DATE NOT NULL,
                end_date   DATE NOT NULL,
                reason     TEXT NOT NULL,
                status     ENUM('PENDING','APPROVED','REJECTED') NOT NULL DEFAULT 'PENDING',
                created_at DATETIME NOT NULL,
                CHECK (end_date >= start_date),
                FOREIGN KEY (user_id) REFERENCES users(id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """)
        # CREATE INDEX does not support IF NOT EXISTS in MySQL — ignore duplicate errors
        for idx_sql in [
            "CREATE INDEX idx_users_email ON users(email)",
            "CREATE INDEX idx_leaves_user_id ON leaves(user_id)",
            "CREATE INDEX idx_leaves_status ON leaves(status)",
        ]:
            try:
                conn.execute(idx_sql)
            except Exception:
                pass  # index already exists
    else:
        # SQLite-compatible DDL (used for tests)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id             INTEGER PRIMARY KEY AUTOINCREMENT,
                name           TEXT NOT NULL,
                email          TEXT NOT NULL UNIQUE,
                password_hash  TEXT NOT NULL,
                role           TEXT NOT NULL DEFAULT 'EMPLOYEE'
                    CHECK(role IN ('EMPLOYEE','MANAGER')),
                leave_balance  INTEGER NOT NULL DEFAULT 20
                    CHECK(leave_balance >= 0)
            )
        """)
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_users_email ON users(email)"
        )
        conn.execute("""
            CREATE TABLE IF NOT EXISTS leaves (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id    INTEGER NOT NULL REFERENCES users(id),
                start_date TEXT NOT NULL,
                end_date   TEXT NOT NULL,
                reason     TEXT NOT NULL,
                status     TEXT NOT NULL DEFAULT 'PENDING'
                    CHECK(status IN ('PENDING','APPROVED','REJECTED')),
                created_at TEXT NOT NULL,
                CHECK(end_date >= start_date)
            )
        """)
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_leaves_user_id ON leaves(user_id)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_leaves_status ON leaves(status)"
        )

    conn.commit()
