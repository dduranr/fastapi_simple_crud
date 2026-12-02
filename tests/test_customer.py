import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.database import Base, get_db
from app.core.config import DATABASE_URL

# Test engine and session
test_engine = create_engine(DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


def test_create_customer():
    """Test creating a customer successfully with default PENDING status."""
    response = client.post(
        "/customers",
        json={"name": "John Doe", "email": "johndoe@example.com"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "John Doe"
    assert data["email"] == "johndoe@example.com"
    assert data["status"] == "PENDING"
    assert "id" in data
    assert "created_at" in data


def test_create_customer_duplicate_email():
    """Test creating a customer with duplicate email returns 400 Bad Request."""
    # First creation
    client.post(
        "/customers",
        json={"name": "Jane Doe", "email": "janedoe@example.com"},
    )
    # Duplicate creation
    response = client.post(
        "/customers",
        json={"name": "Jane Duplicate", "email": "janedoe@example.com"},
    )
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]
