"""
Pydantic schemas for request/response validation.
Ensures type safety and automatic documentation.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr, Field


# ==================== User Schemas ====================

class UserBase(BaseModel):
    """Base user schema with common fields."""
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)
    full_name: Optional[str] = None
    age: Optional[int] = Field(None, ge=13, le=120)
    weight_kg: Optional[float] = Field(None, gt=0)
    height_cm: Optional[float] = Field(None, gt=0)


class UserCreate(UserBase):
    """Schema for user registration."""
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    """Schema for user profile updates."""
    full_name: Optional[str] = None
    age: Optional[int] = Field(None, ge=13, le=120)
    weight_kg: Optional[float] = Field(None, gt=0)
    height_cm: Optional[float] = Field(None, gt=0)


class UserResponse(UserBase):
    """Response schema for user data."""
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== Workout Schemas ====================

class WorkoutBase(BaseModel):
    """Base workout schema."""
    exercise_name: str = Field(..., min_length=1, max_length=255)
    duration_minutes: int = Field(..., gt=0)
    calories_burned: Optional[float] = Field(None, ge=0)
    intensity: str = Field(..., pattern="^(low|medium|high)$")
    description: Optional[str] = None
    workout_date: Optional[datetime] = None


class WorkoutCreate(WorkoutBase):
    """Schema for creating workouts."""
    pass


class WorkoutUpdate(BaseModel):
    """Schema for updating workouts."""
    exercise_name: Optional[str] = None
    duration_minutes: Optional[int] = Field(None, gt=0)
    calories_burned: Optional[float] = Field(None, ge=0)
    intensity: Optional[str] = Field(None, pattern="^(low|medium|high)$")
    description: Optional[str] = None


class WorkoutResponse(WorkoutBase):
    """Response schema for workout data."""
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== Goal Schemas ====================

class GoalBase(BaseModel):
    """Base goal schema."""
    goal_type: str = Field(..., min_length=1, max_length=100)
    target_value: float = Field(..., gt=0)
    current_value: float = Field(..., ge=0)
    unit: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = None
    target_date: Optional[datetime] = None


class GoalCreate(GoalBase):
    """Schema for creating goals."""
    pass


class GoalUpdate(BaseModel):
    """Schema for updating goals."""
    target_value: Optional[float] = Field(None, gt=0)
    current_value: Optional[float] = Field(None, ge=0)
    unit: Optional[str] = None
    description: Optional[str] = None
    is_completed: Optional[bool] = None
    target_date: Optional[datetime] = None


class GoalResponse(GoalBase):
    """Response schema for goal data."""
    id: int
    user_id: int
    is_completed: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== Nutrition Schemas ====================

class NutritionLogBase(BaseModel):
    """Base nutrition log schema."""
    meal_type: str = Field(..., pattern="^(breakfast|lunch|dinner|snack)$")
    food_item: str = Field(..., min_length=1, max_length=255)
    calories: float = Field(..., ge=0)
    protein_g: Optional[float] = Field(None, ge=0)
    carbs_g: Optional[float] = Field(None, ge=0)
    fat_g: Optional[float] = Field(None, ge=0)
    quantity: Optional[str] = None
    notes: Optional[str] = None
    logged_date: Optional[datetime] = None


class NutritionLogCreate(NutritionLogBase):
    """Schema for creating nutrition logs."""
    pass


class NutritionLogUpdate(BaseModel):
    """Schema for updating nutrition logs."""
    meal_type: Optional[str] = Field(None, pattern="^(breakfast|lunch|dinner|snack)$")
    food_item: Optional[str] = None
    calories: Optional[float] = Field(None, ge=0)
    protein_g: Optional[float] = Field(None, ge=0)
    carbs_g: Optional[float] = Field(None, ge=0)
    fat_g: Optional[float] = Field(None, ge=0)
    quantity: Optional[str] = None
    notes: Optional[str] = None


class NutritionLogResponse(NutritionLogBase):
    """Response schema for nutrition log data."""
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== Authentication Schemas ====================

class Token(BaseModel):
    """OAuth2 token response."""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Token payload data."""
    user_id: Optional[int] = None
