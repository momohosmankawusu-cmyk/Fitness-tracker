"""
CRUD (Create, Read, Update, Delete) operations for the Fitness Tracker API.
Contains database query functions for all models.
"""
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import and_

from models import User, Workout, Goal, NutritionLog
from schemas import (
    UserCreate, UserUpdate, WorkoutCreate, WorkoutUpdate,
    GoalCreate, GoalUpdate, NutritionLogCreate, NutritionLogUpdate
)
from auth import get_password_hash


# ==================== User CRUD ====================

def get_user(db: Session, user_id: int) -> User:
    """Get user by ID."""
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_email(db: Session, email: str) -> User:
    """Get user by email."""
    return db.query(User).filter(User.email == email).first()


def get_user_by_username(db: Session, username: str) -> User:
    """Get user by username."""
    return db.query(User).filter(User.username == username).first()


def get_users(db: Session, skip: int = 0, limit: int = 100) -> list[User]:
    """Get all users with pagination."""
    return db.query(User).offset(skip).limit(limit).all()


def create_user(db: Session, user: UserCreate) -> User:
    """Create a new user."""
    db_user = User(
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        age=user.age,
        weight_kg=user.weight_kg,
        height_cm=user.height_cm,
        hashed_password=get_password_hash(user.password),
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user(db: Session, user_id: int, user_update: UserUpdate) -> User:
    """Update user profile."""
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        return None
    
    update_data = user_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_user, key, value)
    
    db_user.updated_at = datetime.utcnow()
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def delete_user(db: Session, user_id: int) -> bool:
    """Delete user by ID."""
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        return False
    db.delete(db_user)
    db.commit()
    return True


# ==================== Workout CRUD ====================

def get_workout(db: Session, user_id: int, workout_id: int) -> Workout:
    """Get workout by ID for specific user."""
    return db.query(Workout).filter(
        and_(Workout.id == workout_id, Workout.user_id == user_id)
    ).first()


def get_user_workouts(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 100
) -> list[Workout]:
    """Get all workouts for a user with pagination."""
    return db.query(Workout).filter(
        Workout.user_id == user_id
    ).offset(skip).limit(limit).all()


def create_workout(db: Session, user_id: int, workout: WorkoutCreate) -> Workout:
    """Create a new workout for user."""
    db_workout = Workout(
        user_id=user_id,
        exercise_name=workout.exercise_name,
        duration_minutes=workout.duration_minutes,
        calories_burned=workout.calories_burned,
        intensity=workout.intensity,
        description=workout.description,
        workout_date=workout.workout_date or datetime.utcnow(),
    )
    db.add(db_workout)
    db.commit()
    db.refresh(db_workout)
    return db_workout


def update_workout(
    db: Session,
    user_id: int,
    workout_id: int,
    workout_update: WorkoutUpdate
) -> Workout:
    """Update a workout."""
    db_workout = db.query(Workout).filter(
        and_(Workout.id == workout_id, Workout.user_id == user_id)
    ).first()
    
    if not db_workout:
        return None
    
    update_data = workout_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_workout, key, value)
    
    db_workout.updated_at = datetime.utcnow()
    db.add(db_workout)
    db.commit()
    db.refresh(db_workout)
    return db_workout


def delete_workout(db: Session, user_id: int, workout_id: int) -> bool:
    """Delete a workout."""
    db_workout = db.query(Workout).filter(
        and_(Workout.id == workout_id, Workout.user_id == user_id)
    ).first()
    if not db_workout:
        return False
    db.delete(db_workout)
    db.commit()
    return True


# ==================== Goal CRUD ====================

def get_goal(db: Session, user_id: int, goal_id: int) -> Goal:
    """Get goal by ID for specific user."""
    return db.query(Goal).filter(
        and_(Goal.id == goal_id, Goal.user_id == user_id)
    ).first()


def get_user_goals(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 100
) -> list[Goal]:
    """Get all goals for a user."""
    return db.query(Goal).filter(
        Goal.user_id == user_id
    ).offset(skip).limit(limit).all()


def create_goal(db: Session, user_id: int, goal: GoalCreate) -> Goal:
    """Create a new goal for user."""
    db_goal = Goal(
        user_id=user_id,
        goal_type=goal.goal_type,
        target_value=goal.target_value,
        current_value=goal.current_value,
        unit=goal.unit,
        description=goal.description,
        target_date=goal.target_date,
    )
    db.add(db_goal)
    db.commit()
    db.refresh(db_goal)
    return db_goal


def update_goal(
    db: Session,
    user_id: int,
    goal_id: int,
    goal_update: GoalUpdate
) -> Goal:
    """Update a goal."""
    db_goal = db.query(Goal).filter(
        and_(Goal.id == goal_id, Goal.user_id == user_id)
    ).first()
    
    if not db_goal:
        return None
    
    update_data = goal_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_goal, key, value)
    
    db_goal.updated_at = datetime.utcnow()
    db.add(db_goal)
    db.commit()
    db.refresh(db_goal)
    return db_goal


def delete_goal(db: Session, user_id: int, goal_id: int) -> bool:
    """Delete a goal."""
    db_goal = db.query(Goal).filter(
        and_(Goal.id == goal_id, Goal.user_id == user_id)
    ).first()
    if not db_goal:
        return False
    db.delete(db_goal)
    db.commit()
    return True


# ==================== Nutrition Log CRUD ====================

def get_nutrition_log(db: Session, user_id: int, log_id: int) -> NutritionLog:
    """Get nutrition log by ID for specific user."""
    return db.query(NutritionLog).filter(
        and_(NutritionLog.id == log_id, NutritionLog.user_id == user_id)
    ).first()


def get_user_nutrition_logs(
    db: Session,
    user_id: int,
    skip: int = 0,
    limit: int = 100
) -> list[NutritionLog]:
    """Get all nutrition logs for a user."""
    return db.query(NutritionLog).filter(
        NutritionLog.user_id == user_id
    ).offset(skip).limit(limit).all()


def create_nutrition_log(
    db: Session,
    user_id: int,
    nutrition_log: NutritionLogCreate
) -> NutritionLog:
    """Create a new nutrition log for user."""
    db_log = NutritionLog(
        user_id=user_id,
        meal_type=nutrition_log.meal_type,
        food_item=nutrition_log.food_item,
        calories=nutrition_log.calories,
        protein_g=nutrition_log.protein_g,
        carbs_g=nutrition_log.carbs_g,
        fat_g=nutrition_log.fat_g,
        quantity=nutrition_log.quantity,
        notes=nutrition_log.notes,
        logged_date=nutrition_log.logged_date or datetime.utcnow(),
    )
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log


def update_nutrition_log(
    db: Session,
    user_id: int,
    log_id: int,
    nutrition_update: NutritionLogUpdate
) -> NutritionLog:
    """Update a nutrition log."""
    db_log = db.query(NutritionLog).filter(
        and_(NutritionLog.id == log_id, NutritionLog.user_id == user_id)
    ).first()
    
    if not db_log:
        return None
    
    update_data = nutrition_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_log, key, value)
    
    db_log.updated_at = datetime.utcnow()
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    return db_log


def delete_nutrition_log(db: Session, user_id: int, log_id: int) -> bool:
    """Delete a nutrition log."""
    db_log = db.query(NutritionLog).filter(
        and_(NutritionLog.id == log_id, NutritionLog.user_id == user_id)
    ).first()
    if not db_log:
        return False
    db.delete(db_log)
    db.commit()
    return True
