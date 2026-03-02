import os
from dotenv import load_dotenv

load_dotenv()  # reads backend/.env if present


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")
    JWT_SECRET = os.environ.get("JWT_SECRET", "jwt-secret-change-in-production")
    JWT_EXPIRY_SECONDS = 86400  # 24 hours

    # Database engine: "mysql" or "sqlite"
    DB_ENGINE = os.environ.get("DB_ENGINE", "mysql")

    # MySQL settings (used when DB_ENGINE=mysql)
    DB_HOST = os.environ.get("DB_HOST", "localhost")
    DB_PORT = int(os.environ.get("DB_PORT", 3306))
    DB_USER = os.environ.get("DB_USER", "root")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "")
    DB_NAME = os.environ.get("DB_NAME", "flowleave")

    # SQLite fallback path (used when DB_ENGINE=sqlite)
    DB_SQLITE_PATH = os.environ.get("DB_SQLITE_PATH", "flowleave.db")


class TestingConfig(Config):
    TESTING = True
    DB_ENGINE = "sqlite"
    DB_SQLITE_PATH = ":memory:"
    JWT_SECRET = "test-jwt-secret-32-bytes-long-key"
