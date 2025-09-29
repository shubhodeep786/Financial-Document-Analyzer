import pytest
from fastapi.testclient import TestClient
from app.main import app
import os

# Set environment variable to use mock database for testing
os.environ["MONGODB_URL"] = "mongodb://nonexistent:27017"

@pytest.fixture
def client():
    """Create test client with mock database"""
    return TestClient(app)

@pytest.fixture
def test_user_data():
    """Test user data"""
    return {
        "email": "test@example.com",
        "username": "testuser",
        "password": "testpass123",
        "role": "viewer"
    }

@pytest.fixture
def admin_user_data():
    """Admin user data"""
    return {
        "email": "admin@example.com",
        "username": "admin",
        "password": "adminpass123",
        "role": "admin"
    }

class TestAuthEndpoints:
    """Test authentication endpoints"""

    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        assert response.json() == {"message": "Financial Document Analyzer API is running"}

    def test_user_registration_success(self, client, test_user_data):
        """Test successful user registration"""
        response = client.post("/auth/register", json=test_user_data)
        # User might already exist from other tests
        if response.status_code == 400 and "already registered" in response.json().get("detail", ""):
            # User already exists, which is acceptable for this test
            assert True
        elif response.status_code == 200:
            data = response.json()
            assert data["email"] == test_user_data["email"]
            assert data["username"] == test_user_data["username"]
            assert data["role"] == test_user_data["role"]
            assert data["is_active"] == True
            assert "id" in data
            assert "hashed_password" in data
        else:
            # Unexpected status code
            assert False, f"Unexpected status code: {response.status_code}, response: {response.text}"

    def test_user_registration_duplicate_email(self, client, test_user_data):
        """Test registration with duplicate email"""
        # First registration
        client.post("/auth/register", json=test_user_data)

        # Second registration with same email
        response = client.post("/auth/register", json=test_user_data)
        assert response.status_code == 400
        assert "Email already registered" in response.json()["detail"]

    def test_user_registration_duplicate_username(self, client, test_user_data):
        """Test registration with duplicate username"""
        # First registration
        client.post("/auth/register", json=test_user_data)

        # Second registration with same username but different email
        duplicate_data = test_user_data.copy()
        duplicate_data["email"] = "different@example.com"

        response = client.post("/auth/register", json=duplicate_data)
        assert response.status_code == 400
        assert "Username already taken" in response.json()["detail"]

    def test_user_registration_invalid_role(self, client):
        """Test registration with invalid role"""
        invalid_data = {
            "email": "invalid@example.com",
            "username": "invaliduser",
            "password": "testpass123",
            "role": "invalid_role"
        }
        response = client.post("/auth/register", json=invalid_data)
        assert response.status_code == 422  # Validation error

    def test_user_login_success(self, client, test_user_data):
        """Test successful user login"""
        # First register the user
        client.post("/auth/register", json=test_user_data)

        # Then login
        login_data = {
            "username": test_user_data["email"],
            "password": test_user_data["password"]
        }
        response = client.post("/auth/login", data=login_data)
        assert response.status_code == 200

        data = response.json()
        assert "access_token" in data
        assert "token_type" in data
        assert data["token_type"] == "bearer"

        # Verify token is a valid JWT
        token = data["access_token"]
        assert isinstance(token, str)
        assert len(token) > 100  # JWT tokens are typically long

    def test_user_login_wrong_password(self, client, test_user_data):
        """Test login with wrong password"""
        # First register the user
        client.post("/auth/register", json=test_user_data)

        # Try login with wrong password
        login_data = {
            "username": test_user_data["email"],
            "password": "wrongpassword"
        }
        response = client.post("/auth/login", data=login_data)
        assert response.status_code == 401
        assert "Incorrect email or password" in response.json()["detail"]

    def test_user_login_nonexistent_user(self, client):
        """Test login with nonexistent user"""
        login_data = {
            "username": "nonexistent@example.com",
            "password": "testpass123"
        }
        response = client.post("/auth/login", data=login_data)
        assert response.status_code == 401
        assert "Incorrect email or password" in response.json()["detail"]

    def test_get_current_user(self, client, test_user_data):
        """Test getting current user information"""
        # Register and login
        client.post("/auth/register", json=test_user_data)
        login_response = client.post("/auth/login", data={
            "username": test_user_data["email"],
            "password": test_user_data["password"]
        })
        token = login_response.json()["access_token"]

        # Get current user
        headers = {"Authorization": f"Bearer {token}"}
        response = client.get("/auth/me", headers=headers)
        assert response.status_code == 200

        data = response.json()
        assert data["email"] == test_user_data["email"]
        assert data["username"] == test_user_data["username"]
        assert data["role"] == test_user_data["role"]

    def test_get_current_user_no_token(self, client):
        """Test getting current user without token"""
        response = client.get("/auth/me")
        assert response.status_code == 401
        assert "Not authenticated" in response.json()["detail"]

    def test_get_current_user_invalid_token(self, client):
        """Test getting current user with invalid token"""
        headers = {"Authorization": "Bearer invalid_token"}
        response = client.get("/auth/me", headers=headers)
        assert response.status_code == 401

    def test_get_users_admin_only(self, client, test_user_data, admin_user_data):
        """Test getting all users (admin only)"""
        # Register regular user and admin
        client.post("/auth/register", json=test_user_data)
        client.post("/auth/register", json=admin_user_data)

        # Login as regular user
        user_login = client.post("/auth/login", data={
            "username": test_user_data["email"],
            "password": test_user_data["password"]
        })
        user_token = user_login.json()["access_token"]

        # Try to get users as regular user (should fail)
        headers = {"Authorization": f"Bearer {user_token}"}
        response = client.get("/auth/users", headers=headers)
        assert response.status_code == 403
        assert "Not enough permissions" in response.json()["detail"]

        # Login as admin
        admin_login = client.post("/auth/login", data={
            "username": admin_user_data["email"],
            "password": admin_user_data["password"]
        })
        admin_token = admin_login.json()["access_token"]

        # Get users as admin (should succeed)
        headers = {"Authorization": f"Bearer {admin_token}"}
        response = client.get("/auth/users", headers=headers)
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 2  # At least the two users we created

        # Check that both users are in the list
        emails = [user["email"] for user in data]
        assert test_user_data["email"] in emails
        assert admin_user_data["email"] in emails