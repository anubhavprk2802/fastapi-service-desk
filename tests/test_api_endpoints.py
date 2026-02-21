import pytest
from fastapi.testclient import TestClient


def test_root(app):
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200
    assert "message" in r.json()


def test_create_get_delete_ticket(app):
    client = TestClient(app)

    payload = {
        "title": "Password Reset",
        "description": "Reset my account password",
        "reporter": "Anubhav",
        "priority": "P1",
        "category": "Account",
    }

    r = client.post("/tickets", json=payload)
    assert r.status_code in (200, 201)

    data = r.json()

    # Your create endpoint might return {"T-0001": {...}} style
    if "ticket_id" in data:
        ticket_id = data["ticket_id"]
    else:
        ticket_id = next(iter(data.keys()))

    r2 = client.get(f"/tickets/{ticket_id}")
    assert r2.status_code == 200
    got = r2.json()
    assert got["ticket_id"] == ticket_id

    r3 = client.delete(f"/tickets/{ticket_id}")
    assert r3.status_code == 200

    r4 = client.get(f"/tickets/{ticket_id}")
    assert r4.status_code == 404


def test_filter_invalid_status_returns_400(app):
    client = TestClient(app)
    r = client.get("/tickets/status/NOT_A_STATUS")
    assert r.status_code in (400, 422)


def test_transitions_flow(app):
    client = TestClient(app)

    # Create ticket
    payload = {
        "title": "Flow Test",
        "description": "Test transitions",
        "reporter": "Anubhav",
        "priority": "P2",
        "category": "Test",
    }
    r = client.post("/tickets", json=payload)
    assert r.status_code in (200, 201)
    data = r.json()
    ticket_id = next(iter(data.keys())) if "ticket_id" not in data else data["ticket_id"]

    # start
    r = client.patch(f"/tickets/{ticket_id}/start", json={"performed_by": "Anubhav"})
    assert r.status_code == 200
    assert r.json()["status"] == "IN_PROGRESS"

    # block
    r = client.patch(
        f"/tickets/{ticket_id}/block",
        json={"performed_by": "Anubhav", "reason": "Waiting vendor"},
    )
    assert r.status_code == 200
    assert r.json()["status"] == "BLOCKED"

    # unblock
    r = client.patch(f"/tickets/{ticket_id}/unblock", json={"performed_by": "Anubhav"})
    assert r.status_code == 200
    assert r.json()["status"] == "IN_PROGRESS"


def test_add_comment(app):
    client = TestClient(app)

    payload = {
        "title": "Comment Test",
        "description": "Test comments",
        "reporter": "Anubhav",
        "priority": "P3",
        "category": "Test",
    }
    r = client.post("/tickets", json=payload)
    assert r.status_code in (200, 201)
    data = r.json()
    ticket_id = next(iter(data.keys())) if "ticket_id" not in data else data["ticket_id"]

    r2 = client.post(
        f"/tickets/{ticket_id}/comments",
        json={"author": "Anubhav", "message": "Hello"},
    )
    assert r2.status_code == 200
