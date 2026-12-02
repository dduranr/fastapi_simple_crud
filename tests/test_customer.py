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
    assert "Ya existe un cliente" in response.json()["detail"]


def test_get_customers():
    """Test listing all customers and filtering by status."""
    # Create an additional customer
    client.post(
        "/customers",
        json={"name": "Bob Smith", "email": "bobsmith@example.com"},
    )
    # Get all customers
    response = client.get("/customers")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 2

    # Get customers filtered by status PENDING
    response_filtered = client.get("/customers?status=PENDING")
    assert response_filtered.status_code == 200
    filtered_data = response_filtered.json()
    assert all(c["status"] == "PENDING" for c in filtered_data)


def test_get_customer_by_id():
    """Test getting a specific customer by ID successfully and handling 404 Not Found."""
    # Create customer to retrieve
    res = client.post(
        "/customers",
        json={"name": "Alice Wonderland", "email": "alice@example.com"},
    )
    customer_id = res.json()["id"]

    # Get by ID successfully
    response = client.get(f"/customers/{customer_id}")
    assert response.status_code == 200
    assert response.json()["id"] == customer_id
    assert response.json()["email"] == "alice@example.com"

    # Get non-existent ID (404)
    response_404 = client.get("/customers/999999")
    assert response_404.status_code == 404
    assert "Cliente no encontrado" in response_404.json()["detail"]

