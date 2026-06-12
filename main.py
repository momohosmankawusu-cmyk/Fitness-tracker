"""
Fitness Tracker API - Main Application
A FastAPI-based REST API for tracking workouts, nutrition, and fitness goals.
Implements OAuth2 + JWT authentication, SQLAlchemy ORM, and follows REST standards.

Endpoints: /docs (Swagger UI) and /redoc (ReDoc documentation)
"""
from datetime import timedelta
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from config import settings
from database import get_db, init_db
from models import User
from schemas import (
    UserCreate, UserResponse, UserUpdate, Token,
    WorkoutCreate, WorkoutResponse, WorkoutUpdate,
    GoalCreate, GoalResponse, GoalUpdate,
    NutritionLogCreate, NutritionLogResponse, NutritionLogUpdate
)
from auth import (
    create_access_token, get_password_hash, verify_password,
    get_current_active_user
)
import crud


# Initialize FastAPI app with documentation
app = FastAPI(
    title="Fitness Tracker API",
    description="A comprehensive REST API for tracking workouts, nutrition, and fitness goals.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# CORS middleware for cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== Startup Event ====================

@app.on_event("startup")
async def startup_event():
    """Initialize database on application startup."""
    init_db()


# ==================== Authentication Endpoints ====================

@app.post("/token", response_model=Token, tags=["Authentication"])
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    OAuth2 compatible token endpoint.
    
    Returns a JWT access token for authenticated users.
    """
    user = crud.get_user_by_email(db, email=form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(
        minutes=settings.access_token_expire_minutes
    )
    access_token = create_access_token(
        data={"sub": user.id},
        expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}


# ==================== User Endpoints ====================

@app.post("/users/register", response_model=UserResponse, tags=["Users"], status_code=201)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user account.
    
    Returns the created user object.
    """
    # Check if email already exists
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Check if username already exists
    db_user = crud.get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )
    
    return crud.create_user(db=db, user=user)


@app.get("/users/me", response_model=UserResponse, tags=["Users"])
async def get_current_user_info(current_user: User = Depends(get_current_active_user)):
    """
    Get current authenticated user's profile.
    """
    return current_user


@app.put("/users/me", response_model=UserResponse, tags=["Users"])
async def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update current user's profile.
    """
    updated_user = crud.update_user(db, user_id=current_user.id, user_update=user_update)
    return updated_user


@app.get("/users/{user_id}", response_model=UserResponse, tags=["Users"])
async def get_user(
    user_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get user profile by ID. Users can only view their own profile.
    """
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this profile"
        )
    
    user = crud.get_user(db, user_id=user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


@app.delete("/users/me", tags=["Users"], status_code=204)
async def delete_current_user(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete current user's account.
    """
    crud.delete_user(db, user_id=current_user.id)


# ==================== Workout Endpoints ====================

@app.post("/workouts", response_model=WorkoutResponse, tags=["Workouts"], status_code=201)
async def create_workout(
    workout: WorkoutCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Create a new workout record.
    """
    return crud.create_workout(db=db, user_id=current_user.id, workout=workout)


@app.get("/workouts", response_model=list[WorkoutResponse], tags=["Workouts"])
async def list_workouts(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all workouts for current user with pagination.
    """
    return crud.get_user_workouts(db, user_id=current_user.id, skip=skip, limit=limit)


@app.get("/workouts/{workout_id}", response_model=WorkoutResponse, tags=["Workouts"])
async def get_workout(
    workout_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific workout by ID.
    """
    workout = crud.get_workout(db, user_id=current_user.id, workout_id=workout_id)
    if not workout:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout not found"
        )
    return workout


@app.put("/workouts/{workout_id}", response_model=WorkoutResponse, tags=["Workouts"])
async def update_workout(
    workout_id: int,
    workout_update: WorkoutUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update a workout record.
    """
    workout = crud.update_workout(
        db, user_id=current_user.id, workout_id=workout_id, workout_update=workout_update
    )
    if not workout:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout not found"
        )
    return workout


@app.delete("/workouts/{workout_id}", tags=["Workouts"], status_code=204)
async def delete_workout(
    workout_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete a workout record.
    """
    success = crud.delete_workout(db, user_id=current_user.id, workout_id=workout_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout not found"
        )


# ==================== Goal Endpoints ====================

@app.post("/goals", response_model=GoalResponse, tags=["Goals"], status_code=201)
async def create_goal(
    goal: GoalCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Create a new fitness goal.
    """
    return crud.create_goal(db=db, user_id=current_user.id, goal=goal)


@app.get("/goals", response_model=list[GoalResponse], tags=["Goals"])
async def list_goals(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all fitness goals for current user.
    """
    return crud.get_user_goals(db, user_id=current_user.id, skip=skip, limit=limit)


@app.get("/goals/{goal_id}", response_model=GoalResponse, tags=["Goals"])
async def get_goal(
    goal_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific goal by ID.
    """
    goal = crud.get_goal(db, user_id=current_user.id, goal_id=goal_id)
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found"
        )
    return goal


@app.put("/goals/{goal_id}", response_model=GoalResponse, tags=["Goals"])
async def update_goal(
    goal_id: int,
    goal_update: GoalUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update a fitness goal.
    """
    goal = crud.update_goal(
        db, user_id=current_user.id, goal_id=goal_id, goal_update=goal_update
    )
    if not goal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found"
        )
    return goal


@app.delete("/goals/{goal_id}", tags=["Goals"], status_code=204)
async def delete_goal(
    goal_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete a fitness goal.
    """
    success = crud.delete_goal(db, user_id=current_user.id, goal_id=goal_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Goal not found"
        )


# ==================== Nutrition Endpoints ====================

@app.post("/nutrition", response_model=NutritionLogResponse, tags=["Nutrition"], status_code=201)
async def log_nutrition(
    nutrition_log: NutritionLogCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Log a nutrition entry (meal/food).
    """
    return crud.create_nutrition_log(db=db, user_id=current_user.id, nutrition_log=nutrition_log)


@app.get("/nutrition", response_model=list[NutritionLogResponse], tags=["Nutrition"])
async def list_nutrition_logs(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get all nutrition logs for current user.
    """
    return crud.get_user_nutrition_logs(db, user_id=current_user.id, skip=skip, limit=limit)


@app.get("/nutrition/{log_id}", response_model=NutritionLogResponse, tags=["Nutrition"])
async def get_nutrition_log(
    log_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific nutrition log by ID.
    """
    log = crud.get_nutrition_log(db, user_id=current_user.id, log_id=log_id)
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Nutrition log not found"
        )
    return log


@app.put("/nutrition/{log_id}", response_model=NutritionLogResponse, tags=["Nutrition"])
async def update_nutrition_log(
    log_id: int,
    nutrition_update: NutritionLogUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update a nutrition log entry.
    """
    log = crud.update_nutrition_log(
        db, user_id=current_user.id, log_id=log_id, nutrition_update=nutrition_update
    )
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Nutrition log not found"
        )
    return log


@app.delete("/nutrition/{log_id}", tags=["Nutrition"], status_code=204)
async def delete_nutrition_log(
    log_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Delete a nutrition log entry.
    """
    success = crud.delete_nutrition_log(db, user_id=current_user.id, log_id=log_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Nutrition log not found"
        )


# ==================== Health Check ====================

@app.get("/health", tags=["Health"], status_code=200)
async def health_check():
    """
    Health check endpoint to verify API is running.
    """
    return {"status": "ok", "message": "Fitness Tracker API is running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
