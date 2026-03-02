from flask import Blueprint, request, jsonify
from schemas import validate_apply_leave, ValidationError
from services import leave_service
from utils.auth import jwt_required

leave_bp = Blueprint("leave", __name__)


@leave_bp.get("/balance")
@jwt_required
def get_balance():
    result = leave_service.get_balance(request.current_user_id)
    return jsonify(result), 200


@leave_bp.post("/apply")
@jwt_required
def apply_leave():
    try:
        data = validate_apply_leave(request.get_json() or {})
    except ValidationError as e:
        return jsonify({"error": "Validation failed", "details": e.messages}), 400

    try:
        leave = leave_service.apply_leave(user_id=request.current_user_id, **data)
        return jsonify({"leave": leave}), 201
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@leave_bp.get("/my")
@jwt_required
def my_leaves():
    leaves = leave_service.get_my_leaves(request.current_user_id)
    return jsonify({"leaves": leaves}), 200


@leave_bp.get("/pending")
@jwt_required
def pending_leaves():
    try:
        leaves = leave_service.get_pending_leaves(request.current_user_id)
        return jsonify({"leaves": leaves}), 200
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403


@leave_bp.post("/<int:leave_id>/approve")
@jwt_required
def approve_leave(leave_id: int):
    try:
        leave = leave_service.approve_leave(leave_id, request.current_user_id)
        return jsonify({"leave": leave}), 200
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except ValueError as e:
        return jsonify({"error": str(e)}), 400


@leave_bp.post("/<int:leave_id>/reject")
@jwt_required
def reject_leave(leave_id: int):
    try:
        leave = leave_service.reject_leave(leave_id, request.current_user_id)
        return jsonify({"leave": leave}), 200
    except PermissionError as e:
        return jsonify({"error": str(e)}), 403
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
