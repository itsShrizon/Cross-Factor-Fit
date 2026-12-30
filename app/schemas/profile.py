from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class ProfileResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: str
    name: str
    email: str
    date_of_birth: date
    age: int
    height_inches: int
    weight_pounds: float
    target_weight_pounds: float | None = None
    gender: str
    activity_level: str
    fitness_goal: str
    body_goal: str
    nutrition_focus: str
    macro_protein_pct: int
    macro_carbs_pct: int
    macro_fat_pct: int
    daily_calorie_goal: int
    daily_calorie_burn_goal: int
    water_goal_oz: int
    bmi: float
    bmi_message: str
    language: str
    streak_count: int


class ProfileUpdateRequest(BaseModel):
    name: str | None = None
    date_of_birth: date | None = None
    height_inches: int | None = Field(default=None, ge=36, le=96)
    weight_pounds: float | None = Field(default=None, ge=50, le=700)
    target_weight_pounds: float | None = Field(default=None, ge=50, le=700)
    gender: str | None = None
    activity_level: str | None = None
    fitness_goal: str | None = None
    body_goal: str | None = None
    nutrition_focus: str | None = None
    daily_calorie_burn_goal: int | None = Field(default=None, ge=50, le=5000)
    water_goal_oz: int | None = Field(default=None, ge=16, le=300)
    language: str | None = None


class MacroTargetsUpdateRequest(BaseModel):
    protein_pct: int = Field(ge=5, le=80)
    carbs_pct: int = Field(ge=5, le=80)
    fat_pct: int = Field(ge=5, le=80)


class WeightLogCreate(BaseModel):
    weight_pounds: float = Field(ge=50, le=700)


class WeightLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    weight_pounds: float
    logged_at: datetime


class OnboardingUpdateRequest(BaseModel):
    primary_goals: list[str] | None = None
    equipment_available: list[str] | None = None
    workout_days_per_week: int | None = Field(default=None, ge=1, le=7)
    session_duration_minutes: int | None = Field(default=None, ge=10, le=180)
    cooking_skill: str | None = None
    diet_preference: str | None = None
    favorite_cuisines: list[str] | None = None
    dislikes: list[str] | None = None
    allergies_religion: list[str] | None = None
    medical_restrictions: list[str] | None = None
    completed: bool | None = None


class OnboardingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: str
    primary_goals: list[str]
    equipment_available: list[str]
    workout_days_per_week: int
    session_duration_minutes: int
    cooking_skill: str
    diet_preference: str
    favorite_cuisines: list[str]
    dislikes: list[str]
    allergies_religion: list[str]
    medical_restrictions: list[str]
    completed: bool
