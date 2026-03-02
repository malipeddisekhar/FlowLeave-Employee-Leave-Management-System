import pytest
from datetime import date, timedelta


def apply_leave(client, token, start_offset=1, end_offset=3, reason="Vacation"):
    today = date.today()
    return client.post(
        "/leave/apply",
        json={
            "start_date": (today + timedelta(days=start_offset)).isoformat(),
            "end_date": (today + timedelta(days=end_offset)).isoformat(),
            "reason": reason,
        },
        headers={"Authorization": f"Bearer {token}"},
    )


def test_apply_leave_success(client, employee_token):
    resp = apply_leave(client, employee_token)
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["leave"]["status"] == "PENDING"


def test_cannot_apply_leave_in_past(client, employee_token):
    today = date.today()
    resp = client.post(
        "/leave/apply",
        json={
            "start_date": (today - timedelta(days=2)).isoformat(),
            "end_date": (today + timedelta(days=1)).isoformat(),
            "reason": "Past leave",
        },
        headers={"Authorization": f"Bearer {employee_token}"},
    )
    assert resp.status_code == 400
    assert "past" in resp.get_json()["error"].lower()


def test_end_date_must_be_after_start_date(client, employee_token):
    today = date.today()
    resp = client.post(
        "/leave/apply",
        json={
            "start_date": (today + timedelta(days=5)).isoformat(),
            "end_date": (today + timedelta(days=3)).isoformat(),
            "reason": "Bad dates",
        },
        headers={"Authorization": f"Bearer {employee_token}"},
    )
    assert resp.status_code == 400


def test_cannot_exceed_leave_balance(client, employee_token):
    today = date.today()
    resp = client.post(
        "/leave/apply",
        json={
            "start_date": (today + timedelta(days=1)).isoformat(),
            "end_date": (today + timedelta(days=30)).isoformat(),
            "reason": "Long vacation",
        },
        headers={"Authorization": f"Bearer {employee_token}"},
    )
    assert resp.status_code == 400
    assert "balance" in resp.get_json()["error"].lower()


def test_only_manager_can_approve(client, employee_token, manager_token):
    leave_resp = apply_leave(client, employee_token)
    leave_id = leave_resp.get_json()["leave"]["id"]

    # Employee tries to approve
    resp = client.post(
        f"/leave/{leave_id}/approve",
        headers={"Authorization": f"Bearer {employee_token}"},
    )
    assert resp.status_code == 403


def test_manager_can_approve(client, employee_token, manager_token):
    leave_resp = apply_leave(client, employee_token)
    leave_id = leave_resp.get_json()["leave"]["id"]

    resp = client.post(
        f"/leave/{leave_id}/approve",
        headers={"Authorization": f"Bearer {manager_token}"},
    )
    assert resp.status_code == 200
    assert resp.get_json()["leave"]["status"] == "APPROVED"


def test_balance_decreases_on_approval(client, employee_token, manager_token):
    # Check initial balance
    bal_resp = client.get("/leave/balance", headers={"Authorization": f"Bearer {employee_token}"})
    initial_balance = bal_resp.get_json()["leave_balance"]

    leave_resp = apply_leave(client, employee_token, start_offset=1, end_offset=3)
    leave_id = leave_resp.get_json()["leave"]["id"]
    duration = leave_resp.get_json()["leave"]["duration_days"]

    client.post(f"/leave/{leave_id}/approve", headers={"Authorization": f"Bearer {manager_token}"})

    bal_resp = client.get("/leave/balance", headers={"Authorization": f"Bearer {employee_token}"})
    new_balance = bal_resp.get_json()["leave_balance"]
    assert new_balance == initial_balance - duration


def test_cannot_approve_already_approved(client, employee_token, manager_token):
    leave_resp = apply_leave(client, employee_token)
    leave_id = leave_resp.get_json()["leave"]["id"]

    client.post(f"/leave/{leave_id}/approve", headers={"Authorization": f"Bearer {manager_token}"})

    resp = client.post(
        f"/leave/{leave_id}/approve",
        headers={"Authorization": f"Bearer {manager_token}"},
    )
    assert resp.status_code == 400
    assert "PENDING" in resp.get_json()["error"] or "approved" in resp.get_json()["error"].lower()


def test_cannot_reject_already_rejected(client, employee_token, manager_token):
    leave_resp = apply_leave(client, employee_token)
    leave_id = leave_resp.get_json()["leave"]["id"]

    client.post(f"/leave/{leave_id}/reject", headers={"Authorization": f"Bearer {manager_token}"})
    resp = client.post(f"/leave/{leave_id}/reject", headers={"Authorization": f"Bearer {manager_token}"})
    assert resp.status_code == 400


def test_unauthorized_access_blocked(client):
    resp = client.get("/leave/balance")
    assert resp.status_code == 401


def test_invalid_state_transition_approved_to_pending(client, employee_token, manager_token):
    leave_resp = apply_leave(client, employee_token)
    leave_id = leave_resp.get_json()["leave"]["id"]

    client.post(f"/leave/{leave_id}/approve", headers={"Authorization": f"Bearer {manager_token}"})

    # Try to reject an already-approved leave
    resp = client.post(f"/leave/{leave_id}/reject", headers={"Authorization": f"Bearer {manager_token}"})
    assert resp.status_code == 400


def test_leave_starts_as_pending(client, employee_token):
    resp = apply_leave(client, employee_token)
    assert resp.get_json()["leave"]["status"] == "PENDING"
