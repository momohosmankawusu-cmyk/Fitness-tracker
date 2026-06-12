"""
Test suite for Fitness Tracker API
Run with: pytest
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app, get_db
from database import Base
from models import User
from auth import get_password_hash


# Test database setup
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_TEST_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)


def override_get_db():
    """Override database dependency for testing."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_and_teardown():
    """Setup and teardown for each test."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


# ==================== Authentication Tests ====================

def test_user_registration():
    """Test user registration endpoint."""
    response = client.post(
        "/users/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "TestPassword123!",
            "full_name": "Test User",
            "age": 25,
            "weight_kg": 75.0,
            "height_cm": 180.0
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["username"] == "testuser"
    assert "hashed_password" not in data


def test_duplicate_email_registration():
    """Test registration with existing email."""
    # First registration
    client.post(
        "/users/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "TestPassword123!"
        }
    )
    
    # Attempt duplicate
    response = client.post(
        "/users/register",
        json={
            "email": "test@example.com",
            "username": "differentuser",
            "password": "TestPassword123!"
        }
    )
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]


def test_login():
    """Test user login and token generation."""
    # Register user first
    client.post(
        "/users/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "TestPassword123!"
        }
    )
    
    # Login
    response = client.post(
        "/token",
        data={"username": "test@example.com", "password": "TestPassword123!"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_invalid_login():
    """Test login with wrong credentials."""
    response = client.post(
        "/token",
        data={"username": "nonexistent@example.com", "password": "wrong"}
    )
    assert response.status_code == 401


# ==================== User Tests ====================

def test_get_current_user():
    """Test getting current user info."""
    # Register and login
    client.post(
        "/users/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "TestPassword123!",
            "full_name": "Test User"
        }
    )
    
    token_response = client.post(
        "/token",
        data={"username": "test@example.com", "password": "TestPassword123!"}
    )
    token = token_response.json()["access_token"]
    
    # Get user info
    response = client.get(
        "/users/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"


def test_protected_endpoint_without_token():
    """Test accessing protected endpoint without token."""
    response = client.get("/users/me")
    assert response.status_code == 403


# ==================== Workout Tests ====================

def get_token():
    """Helper to get authentication token."""
    client.post(
        "/users/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "TestPassword123!"
        }
    )
    response = client.post(
        "/token",
        data={"username": "test@example.com", "password": "TestPassword123!"}
    )
    return response.json()["access_token"]


def test_create_workout():
    """Test creating a workout."""
    token = get_token()
    
    response = client.post(
        "/workouts",
        json={
            "exercise_name": "Running",
            "duration_minutes": 30,
            "calories_burned": 350,
            "intensity": "high",
            "description": "5km run"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["exercise_name"] == "Running"
    assert data["intensity"] == "high"


def test_get_workouts():
    """Test retrieving user's workouts."""
    token = get_token()
    
    # Create workout
    client.post(
        "/workouts",
        json={
            "exercise_name": "Running",
            "duration_minutes": 30,
            "calories_burned": 350,
            "intensity": "high"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # Get workouts
    response = client.get(
        "/workouts",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert len(response.json()) == 1


# ==================== Goal Tests ====================

def test_create_goal():
    """Test creating a fitness goal."""
    token = get_token()
    
    response = client.post(
        "/goals",
        json={
            "goal_type": "weight_loss",
            "target_value": 70,
            "current_value": 75,
            "unit": "kg",
            "description": "Lose 5kg"
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["goal_type"] == "weight_loss"


# ==================== Nutrition Tests ====================

def test_log_nutrition():
    """Test logging nutrition entry."""
    token = get_token()
    
    response = client.post(
        "/nutrition",
        json={
            "meal_type": "breakfast",
            "food_item": "Oatmeal",
            "calories": 350,
            "protein_g": 10,
            "carbs_g": 55,
            "fat_g": 8
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["food_item"] == "Oatmeal"
    assert data["meal_type"] == "breakfast"


# ==================== Health Check ====================

def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
