# Fitness Tracker API

A comprehensive REST API for tracking workouts, nutrition, and fitness goals, built with FastAPI and PostgreSQL.

## Project Overview

This API implements industry-standard practices including:
- **FastAPI Framework** - Modern, fast Python web framework
- **OAuth2 + JWT Authentication** - Secure token-based authentication
- **PostgreSQL + SQLAlchemy** - Robust database with ORM
- **REST Standards** - Predictable endpoints with proper HTTP methods
- **Type Annotations** - Full Python type hints for clarity
- **Automatic Documentation** - Swagger UI and ReDoc
- **Async/Await** - Asynchronous programming for I/O operations

## Alignment with Sustainable Development Goals

This project aligns with **SDG 3: Good Health and Well-being** by providing tools to help individuals:
- Track their fitness progress
- Monitor nutrition and calorie intake
- Set and achieve health goals
- Maintain an active lifestyle

## Project Structure

```
fitness/
├── main.py              # Main FastAPI application with all endpoints
├── config.py           # Configuration and environment settings
├── database.py         # Database connection and session management
├── models.py           # SQLAlchemy ORM models
├── schemas.py          # Pydantic validation schemas
├── auth.py             # OAuth2 + JWT authentication
├── crud.py             # CRUD operations (Create, Read, Update, Delete)
├── requirements.txt    # Python dependencies
├── .env.example        # Environment configuration template
└── README.md           # This file
```

## Installation & Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and update with your settings:

```bash
cp .env.example .env
```

Edit `.env` with your database credentials:

```env
DATABASE_URL=postgresql://user:password@localhost/fitness_tracker
SECRET_KEY=your-super-secret-key-change-this
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DEBUG=False
```

### 3. Database Setup

**Option A: Using psql directly**

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE fitness_tracker;

# Exit psql
\q
```

**Option B: Using pgAdmin (GUI)**
1. Open pgAdmin
2. Create new database named `fitness_tracker`

### 4. Run the Application

```bash
# Development with auto-reload
uvicorn main:app --reload

# Production
uvicorn main:app --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

## API Documentation

### Interactive Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## Core Requirements Implementation

### ✅ Framework: FastAPI
All endpoints use FastAPI for high performance and type safety.

### ✅ CRUD Operations
Complete Create, Read, Update, Delete operations for:
- Users (registration, profile management)
- Workouts (exercise tracking)
- Goals (fitness objectives)
- Nutrition (meal logging)

### ✅ Database Integration
PostgreSQL with SQLAlchemy ORM providing:
- Type-safe queries
- Relationship management
- Automatic schema creation

### ✅ Dependency Injection
Database sessions injected via `Depends(get_db)` pattern for clean code:

```python
@app.post("/workouts", response_model=WorkoutResponse)
async def create_workout(
    workout: WorkoutCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    return crud.create_workout(db=db, user_id=current_user.id, workout=workout)
```

### ✅ Authentication & Authorization
OAuth2 with JWT tokens:
- User registration with email/password
- Token generation at `/token` endpoint
- Protected endpoints require valid JWT token
- Role-based access (users access their own data)

```python
# Protected endpoint
@app.get("/users/me")
async def get_current_user_info(current_user: User = Depends(get_current_active_user)):
    return current_user
```

### ✅ REST Standards
- **Predictable Endpoints**: `/users`, `/workouts`, `/goals`, `/nutrition`
- **HTTP Methods**: GET (read), POST (create), PUT (update), DELETE (remove)
- **Status Codes**: 
  - 200 OK (success)
  - 201 Created (resource created)
  - 400 Bad Request (validation error)
  - 401 Unauthorized (invalid credentials)
  - 403 Forbidden (insufficient permissions)
  - 404 Not Found (resource not found)

### ✅ Automatic Documentation
- Swagger UI at `/docs` with interactive testing
- ReDoc at `/redoc` for API reference
- Automatic OpenAPI schema generation

### ✅ Asynchronous Programming
Async/await demonstration with I/O-bound operations:
- Database queries execute asynchronously
- Multiple requests can be handled concurrently

```python
async def get_user(user_id: int, db: Session = Depends(get_db)):
    # Async database operation
    user = db.query(User).filter(User.id == user_id).first()
    return user
```

### ✅ Type Annotations
Full Python type hints throughout:

```python
def create_user(db: Session, user: UserCreate) -> User:
    """Create a new user with type safety."""
    db_user = User(
        email=user.email,
        username=user.username,
        hashed_password=get_password_hash(user.password),
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user
```

## API Endpoints Reference

### Authentication
- `POST /token` - Login (returns JWT token)

### Users
- `POST /users/register` - Register new user
- `GET /users/me` - Get current user profile
- `PUT /users/me` - Update current user profile
- `GET /users/{user_id}` - Get user by ID
- `DELETE /users/me` - Delete current user account

### Workouts
- `POST /workouts` - Create workout
- `GET /workouts` - List user's workouts
- `GET /workouts/{workout_id}` - Get specific workout
- `PUT /workouts/{workout_id}` - Update workout
- `DELETE /workouts/{workout_id}` - Delete workout

### Goals
- `POST /goals` - Create fitness goal
- `GET /goals` - List user's goals
- `GET /goals/{goal_id}` - Get specific goal
- `PUT /goals/{goal_id}` - Update goal
- `DELETE /goals/{goal_id}` - Delete goal

### Nutrition
- `POST /nutrition` - Log meal/nutrition entry
- `GET /nutrition` - List nutrition logs
- `GET /nutrition/{log_id}` - Get specific nutrition log
- `PUT /nutrition/{log_id}` - Update nutrition log
- `DELETE /nutrition/{log_id}` - Delete nutrition log

### Health
- `GET /health` - Health check endpoint

## Database Models

### User
```python
- id: int (primary key)
- email: str (unique)
- username: str (unique)
- full_name: str
- hashed_password: str
- age: int
- weight_kg: float
- height_cm: float
- is_active: bool
- created_at: datetime
- updated_at: datetime
```

### Workout
```python
- id: int (primary key)
- user_id: int (foreign key)
- exercise_name: str
- duration_minutes: int
- calories_burned: float
- intensity: str (low, medium, high)
- description: str
- workout_date: datetime
- created_at: datetime
- updated_at: datetime
```

### Goal
```python
- id: int (primary key)
- user_id: int (foreign key)
- goal_type: str
- target_value: float
- current_value: float
- unit: str (kg, reps, km, etc.)
- description: str
- is_completed: bool
- target_date: datetime
- created_at: datetime
- updated_at: datetime
```

### NutritionLog
```python
- id: int (primary key)
- user_id: int (foreign key)
- meal_type: str (breakfast, lunch, dinner, snack)
- food_item: str
- calories: float
- protein_g: float
- carbs_g: float
- fat_g: float
- quantity: str
- notes: str
- logged_date: datetime
- created_at: datetime
- updated_at: datetime
```

## Example Usage

### 1. Register User

```bash
curl -X POST "http://localhost:8000/users/register" \
  -H "Content-Type: application/json" \
  -d {
    "email": "john@example.com",
    "username": "john_doe",
    "password": "SecurePassword123!",
    "full_name": "John Doe",
    "age": 28,
    "weight_kg": 75.5,
    "height_cm": 180
  }
```

### 2. Login

```bash
curl -X POST "http://localhost:8000/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=john@example.com&password=SecurePassword123!"
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. Create Workout

```bash
curl -X POST "http://localhost:8000/workouts" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d {
    "exercise_name": "Running",
    "duration_minutes": 30,
    "calories_burned": 350,
    "intensity": "high",
    "description": "5km run in the park"
  }
```

### 4. Create Goal

```bash
curl -X POST "http://localhost:8000/goals" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d {
    "goal_type": "weight_loss",
    "target_value": 70,
    "current_value": 75,
    "unit": "kg",
    "description": "Lose 5kg by June 2026"
  }
```

### 5. Log Nutrition

```bash
curl -X POST "http://localhost:8000/nutrition" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d {
    "meal_type": "breakfast",
    "food_item": "Oatmeal with berries",
    "calories": 350,
    "protein_g": 10,
    "carbs_g": 55,
    "fat_g": 8,
    "quantity": "1 bowl"
  }
```

## Security Features

- **Password Hashing**: Uses bcrypt for secure password storage
- **JWT Tokens**: Stateless authentication with expiration
- **CORS Support**: Cross-origin requests configured
- **Input Validation**: Pydantic schemas validate all inputs
- **Authorization**: Users can only access their own data

## Testing

Run tests using pytest:

```bash
pytest
```

## Deployment

### Docker Setup

Create `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:

```bash
docker build -t fitness-api .
docker run -p 8000:8000 --env-file .env fitness-api
```

## Industry Standards Compliance

✅ **Open-Source License**: MIT License (can be added)
✅ **Collaborative Development**: Git-ready with clear structure
✅ **RESTful Design**: Predictable endpoints (/items/{id})
✅ **HTTP Methods**: GET, POST, PUT, DELETE properly used
✅ **Status Codes**: Comprehensive HTTP status code usage
✅ **Security**: Password hashing, JWT, role-based access
✅ **Scalability**: Stateless design, database connection pooling
✅ **Documentation**: Swagger UI and ReDoc functional

## Troubleshooting

### Database Connection Error
```
sqlalchemy.exc.OperationalError: could not translate host name "localhost" to address
```
- Ensure PostgreSQL is running
- Check DATABASE_URL in .env is correct

### Module Import Errors
```
ModuleNotFoundError: No module named 'sqlalchemy'
```
- Run `pip install -r requirements.txt`

### JWT Token Invalid
```
"Could not validate credentials"
```
- Ensure token is passed in Authorization header: `Bearer YOUR_TOKEN`
- Check token hasn't expired
- Verify SECRET_KEY matches in config

## Future Enhancements

- User profile pictures
- Social features (friend requests, activity feed)
- Advanced analytics and reports
- Mobile app integration
- Third-party API integration (fitness trackers)
- Real-time notifications
- Advanced meal planning

## License

MIT License - See LICENSE file for details

## Contributors

Academic project for Limkokwing University of Creative Technology
Faculty of Information & Communications Technology

## Support

For issues or questions, please refer to the API documentation at `/docs`
#   F i t n e s s - t r a c k e r  
 