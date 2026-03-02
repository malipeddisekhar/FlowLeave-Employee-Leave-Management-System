from datetime import date, datetime, timezone

from models import get_conn
from utils.logger import get_logger

logger = get_logger(__name__)


def get_balance(user_id: int) -> dict:
    conn = get_conn()
    row = conn.execute("SELECT leave_balance FROM users WHERE id = ?", (user_id,)).fetchone()
    if not row:
        raise ValueError("User not found")
    return {"leave_balance": row["leave_balance"]}


def apply_leave(user_id: int, start_date: date, end_date: date, reason: str) -> dict:
    today = date.today()
    if start_date < today:
        logger.warning("rule_violation", rule="start_in_past", user_id=user_id)
        raise ValueError("Leave cannot start in the past")

    if end_date <= start_date:
        logger.warning("rule_violation", rule="end_before_start", user_id=user_id)
        raise ValueError("End date must be after start date")

    conn = get_conn()
    user_row = conn.execute("SELECT leave_balance FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user_row:
        raise ValueError("User not found")

    duration = (end_date - start_date).days + 1
    if duration > user_row["leave_balance"]:
        logger.warning("rule_violation", rule="exceeds_balance", user_id=user_id,
                       requested=duration, available=user_row["leave_balance"])
        raise ValueError(
            f"Leave duration ({duration} days) exceeds available balance ({user_row['leave_balance']} days)"
        )

    created_at = datetime.now(timezone.utc).replace(tzinfo=None)  # naive UTC for DB storage
    cursor = conn.execute(
        "INSERT INTO leaves (user_id, start_date, end_date, reason, status, created_at) VALUES (?, ?, ?, ?, 'PENDING', ?)",
        (user_id, start_date.isoformat(), end_date.isoformat(), reason, created_at),
    )
    conn.commit()
    leave_id = cursor.lastrowid
    logger.info("leave_applied", leave_id=leave_id, user_id=user_id, duration=duration)
    return {
        "id": leave_id,
        "user_id": user_id,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "reason": reason,
        "status": "PENDING",
        "duration_days": duration,
        "created_at": created_at.isoformat() if isinstance(created_at, datetime) else str(created_at),
    }


def get_my_leaves(user_id: int) -> list:
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM leaves WHERE user_id = ? ORDER BY created_at DESC", (user_id,)
    ).fetchall()
    return [_row_to_dict(r) for r in rows]


def get_pending_leaves(manager_id: int) -> list:
    conn = get_conn()
    manager = conn.execute("SELECT role FROM users WHERE id = ?", (manager_id,)).fetchone()
    if not manager or manager["role"] != "MANAGER":
        raise PermissionError("Only managers can view pending leaves")
    rows = conn.execute(
        "SELECT * FROM leaves WHERE status = 'PENDING' ORDER BY created_at ASC"
    ).fetchall()
    return [_row_to_dict(r) for r in rows]


def approve_leave(leave_id: int, manager_id: int) -> dict:
    conn = get_conn()
    manager = conn.execute("SELECT role FROM users WHERE id = ?", (manager_id,)).fetchone()
    if not manager or manager["role"] != "MANAGER":
        raise PermissionError("Only managers can approve leave")

    leave = conn.execute("SELECT * FROM leaves WHERE id = ?", (leave_id,)).fetchone()
    if not leave:
        raise ValueError("Leave request not found")

    if leave["status"] != "PENDING":
        logger.warning("rule_violation", rule="invalid_transition", leave_id=leave_id,
                       current_status=leave["status"], attempted="APPROVE")
        raise ValueError(
            f"Cannot approve leave with status '{leave['status']}'. Only PENDING leaves can be approved."
        )

    raw_start = leave["start_date"]
    raw_end   = leave["end_date"]
    start_date = raw_start if isinstance(raw_start, date) else date.fromisoformat(str(raw_start))
    end_date   = raw_end   if isinstance(raw_end,   date) else date.fromisoformat(str(raw_end))
    duration = (end_date - start_date).days + 1

    user = conn.execute("SELECT leave_balance FROM users WHERE id = ?", (leave["user_id"],)).fetchone()
    if duration > user["leave_balance"]:
        raise ValueError("Employee no longer has sufficient balance")

    conn.execute("UPDATE leaves SET status = 'APPROVED' WHERE id = ?", (leave_id,))
    conn.execute("UPDATE users SET leave_balance = leave_balance - ? WHERE id = ?", (duration, leave["user_id"]))
    conn.commit()
    logger.info("leave_approved", leave_id=leave_id, manager_id=manager_id,
                employee_id=leave["user_id"], duration=duration)

    updated = conn.execute("SELECT * FROM leaves WHERE id = ?", (leave_id,)).fetchone()
    return _row_to_dict(updated)


def reject_leave(leave_id: int, manager_id: int) -> dict:
    conn = get_conn()
    manager = conn.execute("SELECT role FROM users WHERE id = ?", (manager_id,)).fetchone()
    if not manager or manager["role"] != "MANAGER":
        raise PermissionError("Only managers can reject leave")

    leave = conn.execute("SELECT * FROM leaves WHERE id = ?", (leave_id,)).fetchone()
    if not leave:
        raise ValueError("Leave request not found")

    if leave["status"] != "PENDING":
        logger.warning("rule_violation", rule="invalid_transition", leave_id=leave_id,
                       current_status=leave["status"], attempted="REJECT")
        raise ValueError(
            f"Cannot reject leave with status '{leave['status']}'. Only PENDING leaves can be rejected."
        )

    conn.execute("UPDATE leaves SET status = 'REJECTED' WHERE id = ?", (leave_id,))
    conn.commit()
    logger.info("leave_rejected", leave_id=leave_id, manager_id=manager_id)

    updated = conn.execute("SELECT * FROM leaves WHERE id = ?", (leave_id,)).fetchone()
    return _row_to_dict(updated)


def _row_to_dict(row) -> dict:
    # MySQL returns date objects; SQLite returns ISO strings — handle both
    raw_start = row["start_date"]
    raw_end   = row["end_date"]
    raw_created = row["created_at"]

    start_date = raw_start if isinstance(raw_start, date) else date.fromisoformat(str(raw_start))
    end_date   = raw_end   if isinstance(raw_end,   date) else date.fromisoformat(str(raw_end))
    duration   = (end_date - start_date).days + 1
    created_at = raw_created.isoformat() if isinstance(raw_created, datetime) else str(raw_created)

    return {
        "id": row["id"],
        "user_id": row["user_id"],
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "reason": row["reason"],
        "status": row["status"],
        "duration_days": duration,
        "created_at": created_at,
    }
