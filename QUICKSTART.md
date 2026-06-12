# Fitness Tracker API - Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Setup PostgreSQL Database

**Windows - Using pgAdmin:**
1. Open pgAdmin (comes with PostgreSQL)
2. Right-click "Databases" → Create → Database
3. Name: `fitness_tracker`

**Or using Command Line:**
```bash
psql -U postgres -c "CREATE DATABASE fitness_tracker;"
```

### Step 3: Configure Environment
```bash
# Copy example to .env
cp .env.example .env

# Edit .env with your PostgreSQL credentials
# Example:
# DATABASE_URL=postgresql://postgres:password@localhost/fitness_tracker
```

### Step 4: Run the Server
```bash
uvicorn main:app --reload --port 8001
```

### Step 5: Access API Documentation
- **Swagger UI**: http://localhost:8001/docs
- **ReDoc**: http://localhost:8001/redoc

## 📋 Basic Workflow

### 1️⃣ Register a User
```bash
curl -X POST "http://localhost:8001/users/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "username": "john_doe",
    "password": "SecurePass123!",
    "full_name": "John Doe",
    "age": 25,
    "weight_kg": 75,
    "height_cm": 180
  }'
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "username": "john_doe",
  "full_name": "John Doe",
  "age": 25,
  "weight_kg": 75.0,
  "height_cm": 180.0,
  "is_active": true,
  "created_at": "2026-06-12T22:55:00",
  "updated_at": "2026-06-12T22:55:00"
}
```

### 2️⃣ Get Access Token (JWT Login)
```bash
curl -X POST "http://localhost:8001/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=SecurePass123!"
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjEsImV4cCI6MTYyMzU0Njk4OH0.signature_here",
  "token_type": "bearer"
}
```

**Token Breakdown:**
- `access_token`: Your JWT token (valid for 30 minutes by default)
- `token_type`: Always "bearer"

**Save the token for subsequent requests:**
```bash
# Linux/Mac
export TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

# Windows PowerShell
$TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

### 3️⃣ Create a Workout (Using JWT Token)
```bash
curl -X POST "http://localhost:8001/workouts" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..." \
  -H "Content-Type: application/json" \
  -d '{
    "exercise_name": "Running",
    "duration_minutes": 30,
    "calories_burned": 350,
    "intensity": "high",
    "description": "5km run in the park"
  }'
```

**Or using saved token variable:**
```bash
curl -X POST "http://localhost:8001/workouts" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "exercise_name": "Running",
    "duration_minutes": 30,
    "calories_burned": 350,
    "intensity": "high"
  }'
```

**Response:**
```json
{
  "id": 1,
  "user_id": 1,
  "exercise_name": "Running",
  "duration_minutes": 30,
  "calories_burned": 350.0,
  "intensity": "high",
  "description": "5km run in the park",
  "workout_date": "2026-06-12T22:55:30",
  "created_at": "2026-06-12T22:55:30",
  "updated_at": "2026-06-12T22:55:30"
}
```

### 4️⃣ Create a Fitness Goal (Using JWT Token)
```bash
curl -X POST "http://localhost:8001/goals" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "goal_type": "weight_loss",
    "target_value": 70,
    "current_value": 75,
    "unit": "kg",
    "description": "Lose 5kg by end of July"
  }'
```

**Response:**
```json
{
  "id": 1,
  "user_id": 1,
  "goal_type": "weight_loss",
  "target_value": 70.0,
  "current_value": 75.0,
  "unit": "kg",
  "description": "Lose 5kg by end of July",
  "is_completed": false,
  "created_at": "2026-06-12T22:55:45",
  "updated_at": "2026-06-12T22:55:45"
}
```

### 5️⃣ Log a Meal (Using JWT Token)
```bash
curl -X POST "http://localhost:8001/nutrition" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "meal_type": "breakfast",
    "food_item": "Oatmeal with berries",
    "calories": 350,
    "protein_g": 10,
    "carbs_g": 55,
    "fat_g": 8,
    "quantity": "1 bowl"
  }'
```

**Response:**
```json
{
  "id": 1,
  "user_id": 1,
  "meal_type": "breakfast",
  "food_item": "Oatmeal with berries",
  "calories": 350.0,
  "protein_g": 10.0,
  "carbs_g": 55.0,
  "fat_g": 8.0,
  "quantity": "1 bowl",
  "notes": null,
  "logged_date": "2026-06-12T22:56:00",
  "created_at": "2026-06-12T22:56:00",
  "updated_at": "2026-06-12T22:56:00"
}
```

## 🛠️ Using Swagger UI (Easiest!)

1. Go to http://localhost:8001/docs
2. Click "Authorize" button
3. Use endpoint POST `/token` to login (get your JWT token)
4. Paste token in Authorize dialog: `Bearer YOUR_TOKEN`
5. Try any endpoint directly from the UI!

## 🔐 JWT Authentication Guide

### What is JWT?
**JWT (JSON Web Token)** is a secure way to transmit user credentials. After login, you receive a token that proves your identity to the API.

### JWT Token Structure
Your token has 3 parts separated by dots:
```
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjEsImV4cCI6MTYyMzU0Njk4OH0.signature
├─ Header (algorithm)          ├─ Payload (user ID + expiry)    └─ Signature (verification)
```

### Getting Your JWT Token
```bash
# Step 1: Login with email and password
curl -X POST "http://localhost:8001/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=SecurePass123!"

# Step 2: Server responds with token
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}

# Step 3: Copy the access_token value
```

### Using JWT in Requests
Every protected endpoint requires the JWT token in the `Authorization` header:

```bash
curl -X GET "http://localhost:8001/users/me" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN"
```

**Header format:** `Authorization: Bearer {token}`

### Token Expiration
- Default validity: **30 minutes**
- After expiry: Login again to get a new token
- Header: `{'Authorization': 'Bearer expired_token'}` → Response: `401 Unauthorized`

### Python Example
```python
import requests
import json

# 1. Register user
register_response = requests.post(
    "http://localhost:8001/users/register",
    json={
        "email": "user@example.com",
        "username": "john_doe",
        "password": "SecurePass123!",
        "full_name": "John Doe"
    }
)

# 2. Get JWT token
token_response = requests.post(
    "http://localhost:8001/token",
    data={"username": "user@example.com", "password": "SecurePass123!"}
)
token = token_response.json()["access_token"]

# 3. Use token in requests
headers = {"Authorization": f"Bearer {token}"}
workouts = requests.get("http://localhost:8001/workouts", headers=headers)
print(workouts.json())
```

### JavaScript Example
```javascript
// 1. Get JWT token
const tokenResponse = await fetch("http://localhost:8001/token", {
  method: "POST",
  headers: {"Content-Type": "application/x-www-form-urlencoded"},
  body: "username=user@example.com&password=SecurePass123!"
});
const { access_token } = await tokenResponse.json();

// 2. Use token in requests
const response = await fetch("http://localhost:8001/workouts", {
  headers: {"Authorization": `Bearer ${access_token}`}
});
const workouts = await response.json();
console.log(workouts);
```

## 📊 Core Features

| Feature | Endpoint | Method |
|---------|----------|--------|
| Register | `/users/register` | POST |
| Login | `/token` | POST |
| My Profile | `/users/me` | GET |
| Update Profile | `/users/me` | PUT |
| Create Workout | `/workouts` | POST |
| View Workouts | `/workouts` | GET |
| Create Goal | `/goals` | POST |
| View Goals | `/goals` | GET |
| Log Nutrition | `/nutrition` | POST |
| View Nutrition | `/nutrition` | GET |
| Health Check | `/health` | GET |

## 🔒 Security Features

- **Password Hashing**: Bcrypt encryption
- **JWT Tokens**: Secure token-based auth
- **Role-Based Access**: Users see only their data
- **Input Validation**: All inputs validated with Pydantic

## 📁 Project Files

```
fitness/
├── main.py              ← FastAPI application & endpoints
├── models.py            ← Database models (User, Workout, Goal, Nutrition)
├── schemas.py           ← Validation schemas (request/response)
├── database.py          ← Database connection & setup
├── auth.py              ← JWT & password handling
├── crud.py              ← Database operations
├── config.py            ← Configuration settings
├── requirements.txt     ← Python dependencies
├── .env.example         ← Environment variables template
├── README.md            ← Full documentation
├── LICENSE              ← MIT License
└── .gitignore           ← Git ignore rules
```

## ⚠️ Common Issues & Solutions

### Issue: "could not translate host name to address"
**Solution**: Check PostgreSQL is running and DATABASE_URL is correct in .env

### Issue: "No module named 'sqlalchemy'"
**Solution**: Run `pip install -r requirements.txt`

### Issue: "Could not validate credentials"
**Solution**: 
- Include `Authorization: Bearer YOUR_TOKEN` in headers
- Check token hasn't expired
- Verify email/password at login

### Issue: Port 8000 already in use
**Solution**: Use different port: `uvicorn main:app --reload --port 8001`

## 🎯 Next Steps

1. ✅ Set up database and .env
2. ✅ Run `uvicorn main:app --reload --port 8001`
3. ✅ Test at http://localhost:8001/docs
4. ✅ Register a user and login with JWT
5. ✅ Create workouts, goals, and nutrition logs
6. ✅ Check data in database

## 📞 Need Help?

- Read [README.md](README.md) for full documentation
- Visit http://localhost:8001/docs for interactive API docs
- Check [DATABASE.md](DATABASE.md) for database setup help
