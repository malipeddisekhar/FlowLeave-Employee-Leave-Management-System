import pytest
from app import create_app
from config import TestingConfig
from models import reset_conn


@pytest.fixture(scope="function")
def app():
    app = create_app(TestingConfig)
    with app.app_context():
        yield app
    reset_conn()


@pytest.fixture
def client(app):
    return app.test_client()


def register_and_login(client, email, password, role="EMPLOYEE", name="Test User"):
    client.post("/register", json={"name": name, "email": email, "password": password, "role": role})
    resp = client.post("/login", json={"email": email, "password": password})
    return resp.get_json()["token"]


@pytest.fixture
def employee_token(client):
    return register_and_login(client, "emp@test.com", "password123", "EMPLOYEE", "Employee One")


@pytest.fixture
def manager_token(client):
    return register_and_login(client, "mgr@test.com", "password123", "MANAGER", "Manager One")
