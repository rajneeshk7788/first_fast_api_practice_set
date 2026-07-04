from fastapi.testclient import TestClient
import pytest
from main import app, USERS_DB

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_and_teardown():
    # Clear DB before each test and reset the auto-increment ID
    USERS_DB.clear()
    import main
    main.user_id_counter = 1
    yield

def test_create_user():
    response = client.post(
        "/users",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "full_name": "Test User",
            "password": "secretpassword"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["username"] == "testuser"
    assert "password" not in data
    assert data["id"] == 1

def test_create_user_validation_error():
    # Invalid email structure
    response = client.post(
        "/users",
        json={
            "email": "not-an-email",
            "username": "testuser",
            "password": "password"
        }
    )
    assert response.status_code == 422

    # Password too short (requires at least 6 characters)
    response = client.post(
        "/users",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "123"
        }
    )
    assert response.status_code == 422

def test_create_duplicate_user():
    client.post(
        "/users",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "password"
        }
    )
    
    # Try duplicate email
    response = client.post(
        "/users",
        json={
            "email": "test@example.com",
            "username": "otheruser",
            "password": "password"
        }
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Email already registered"

    # Try duplicate username
    response = client.post(
        "/users",
        json={
            "email": "other@example.com",
            "username": "testuser",
            "password": "password"
        }
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Username already taken"

def test_get_users():
    client.post(
        "/users",
        json={
            "email": "user1@example.com",
            "username": "user1",
            "password": "password"
        }
    )
    client.post(
        "/users",
        json={
            "email": "user2@example.com",
            "username": "user2",
            "password": "password"
        }
    )
    
    response = client.get("/users")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["username"] == "user1"
    assert data[1]["username"] == "user2"

def test_get_single_user():
    client.post(
        "/users",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "password"
        }
    )
    response = client.get("/users/1")
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"

    response = client.get("/users/999")
    assert response.status_code == 404

def test_update_user():
    client.post(
        "/users",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "password"
        }
    )
    
    response = client.put(
        "/users/1",
        json={
            "full_name": "Updated Name",
            "email": "newemail@example.com"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Updated Name"
    assert data["email"] == "newemail@example.com"

    # Test update not found
    response = client.put(
        "/users/999",
        json={"username": "newusername"}
    )
    assert response.status_code == 404

def test_delete_user():
    client.post(
        "/users",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "password"
        }
    )
    response = client.delete("/users/1")
    assert response.status_code == 200
    assert response.json()["status"] == "success"

    # Verify user is deleted
    response = client.get("/users/1")
    assert response.status_code == 404

    # Test delete not found
    response = client.delete("/users/999")
    assert response.status_code == 404
