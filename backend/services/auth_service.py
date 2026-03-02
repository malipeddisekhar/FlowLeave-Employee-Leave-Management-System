import hashlib
import os

from models import get_conn
from utils.logger import get_logger

logger = get_logger(__name__)


def _hash_password(password: str) -> str:
    salt = os.urandom(16).hex()
    hashed = hashlib.sha256((salt + password).encode()).hexdigest()
    return f"{salt}:{hashed}"


def _verify_password(password: str, password_hash: str) -> bool:
    try:
        salt, hashed = password_hash.split(":", 1)
        return hashlib.sha256((salt + password).encode()).hexdigest() == hashed
    except Exception:
        return False


def register(name: str, email: str, password: str, role: str = "EMPLOYEE") -> dict:
    conn = get_conn()
    row = conn.execute("SELECT id FROM users WHERE email = ?", (email.lower(),)).fetchone()
    if row:
        raise ValueError("Email already registered")

    password_hash = _hash_password(password)
    cursor = conn.execute(
        "INSERT INTO users (name, email, password_hash, role, leave_balance) VALUES (?, ?, ?, ?, 20)",
        (name, email.lower(), password_hash, role.upper()),
    )
    conn.commit()
    user_id = cursor.lastrowid
    logger.info("user_registered", user_id=user_id, role=role)
    return {"id": user_id, "name": name, "email": email.lower(), "role": role.upper(), "leave_balance": 20}


def login(email: str, password: str) -> dict:
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email.lower(),)).fetchone()
    if not row or not _verify_password(password, row["password_hash"]):
        raise ValueError("Invalid email or password")
    logger.info("user_login", user_id=row["id"])
    return {
        "id": row["id"],
        "name": row["name"],
        "email": row["email"],
        "role": row["role"],
        "leave_balance": row["leave_balance"],
    }
