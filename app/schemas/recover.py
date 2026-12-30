from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class ReadinessCreate(BaseModel):
    sleep_hours: float = Field(ge=0.0, le=24.0)
    last_meal_three_hours_before_bed: bool = True
    soreness_scale: int = Field(ge=1, le=5)
    stress_scale: int = Field(ge=1, le=5)
    gut_scale: int = Field(ge=1, le=5)
    water_target_met: bool = False


class ReadinessResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    log_date: date
    sleep_hours: float
    last_meal_three_hours_before_bed: bool
    soreness_scale: int
    stress_scale: int
    gut_scale: int
    water_target_met: bool
    total_score: int
    label: str
    short_tip: str


class SleepLogCreate(BaseModel):
    hours: float = Field(ge=0.5, le=24.0)
    quality: int = Field(ge=1, le=5)


class SleepLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    log_date: date
    hours: float
    quality: int
    created_at: datetime


class JournalEntryCreate(BaseModel):
    title: str = Field(min_length=1, max_length=160)
    mood_emoji_index: int = Field(default=2, ge=0, le=4)
    reflection: str = ""
    gratitude: str = ""


class JournalEntryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    title: str
    mood_emoji_index: int
    reflection: str
    gratitude: str


class RecoverySessionCreate(BaseModel):
    session_type: str = Field(pattern="^(breathing|meditation|mobility)$")
    title: str = Field(min_length=1, max_length=120)
    duration_minutes: int = Field(ge=1, le=180)


class RecoverySessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    session_type: str
    title: str
    duration_minutes: int
    completed_at: datetime
