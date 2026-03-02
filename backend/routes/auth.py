from flask import Blueprint, request, jsonify
from schemas import validate_register, validate_login, ValidationError
from services import auth_service
from utils.auth import create_token

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    try:
        data = validate_register(request.get_json() or {})
    except ValidationError as e:
        return jsonify({"error": "Validation failed", "details": e.messages}), 400

    try:
        user = auth_service.register(**data)
        return jsonify({"user": {k: v for k, v in user.items() if k != "password_hash"}}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 409


@auth_bp.post("/login")
def login():
    try:
        data = validate_login(request.get_json() or {})
    except ValidationError as e:
        return jsonify({"error": "Validation failed", "details": e.messages}), 400

    try:
        user = auth_service.login(**data)
        token = create_token(user["id"], user["role"])
        safe_user = {k: v for k, v in user.items() if k != "password_hash"}
        return jsonify({"token": token, "user": safe_user}), 200
    except ValueError as e:
        return jsonify({"error": str(e)}), 401
