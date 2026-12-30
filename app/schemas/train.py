from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class WorkoutResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    category: str
    difficulty: str
    duration_minutes: int
    met_value: float
    equipment: list[str]
    exercises: list[dict]
    is_premium: bool
    description: str


class WorkoutLogCreate(BaseModel):
    workout_id: str | None = None
    workout_type: str = Field(min_length=1, max_length=100)
    duration_minutes: int = Field(ge=1, le=600)
    calories_burned: int | None = Field(default=None, ge=0, le=5000)
    met_value: float | None = Field(default=6.0, ge=1.0, le=20.0)
    notes: str | None = None


class WorkoutLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    workout_id: str | None = None
    workout_type: str
    date: datetime
    duration_minutes: int
    calories_burned: int
    notes: str | None = None


class AiCoachGenerateRequest(BaseModel):
    focus_area: str = Field(default="Full Body", max_length=60)
    duration_minutes: int = Field(default=25, ge=10, le=120)
    intensity: str = Field(default="Moderate", max_length=30)
    voice_coach_enabled: bool = True


class AiCoachSessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    focus_area: str
    duration_minutes: int
    intensity: str
    voice_coach_enabled: bool
    generated_plan: list[dict]
    created_at: datetime
