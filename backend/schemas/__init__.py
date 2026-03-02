from datetime import date


class ValidationError(Exception):
    def __init__(self, messages):
        self.messages = messages
        super().__init__(str(messages))


def validate_register(data: dict) -> dict:
    errors = {}
    name = data.get("name", "")
    if not name or not isinstance(name, str) or not name.strip():
        errors["name"] = "Name is required"
    email = data.get("email", "")
    if not email or not isinstance(email, str) or "@" not in email:
        errors["email"] = "Valid email is required"
    password = data.get("password", "")
    if not password or not isinstance(password, str) or len(password) < 6:
        errors["password"] = "Password must be at least 6 characters"
    role = data.get("role", "EMPLOYEE")
    if role not in ("EMPLOYEE", "MANAGER"):
        errors["role"] = "Role must be EMPLOYEE or MANAGER"
    if errors:
        raise ValidationError(errors)
    return {"name": name.strip(), "email": email.strip().lower(), "password": password, "role": role}


def validate_login(data: dict) -> dict:
    errors = {}
    email = data.get("email", "")
    if not email or not isinstance(email, str) or "@" not in email:
        errors["email"] = "Valid email is required"
    password = data.get("password", "")
    if not password or not isinstance(password, str):
        errors["password"] = "Password is required"
    if errors:
        raise ValidationError(errors)
    return {"email": email.strip().lower(), "password": password}


def validate_apply_leave(data: dict) -> dict:
    errors = {}
    start_date_str = data.get("start_date", "")
    end_date_str = data.get("end_date", "")
    reason = data.get("reason", "")

    start_date = None
    end_date = None

    try:
        start_date = date.fromisoformat(str(start_date_str))
    except (ValueError, TypeError):
        errors["start_date"] = "Valid start date (YYYY-MM-DD) is required"

    try:
        end_date = date.fromisoformat(str(end_date_str))
    except (ValueError, TypeError):
        errors["end_date"] = "Valid end date (YYYY-MM-DD) is required"

    if not reason or not isinstance(reason, str) or not reason.strip():
        errors["reason"] = "Reason is required"

    if errors:
        raise ValidationError(errors)
    return {"start_date": start_date, "end_date": end_date, "reason": reason.strip()}
