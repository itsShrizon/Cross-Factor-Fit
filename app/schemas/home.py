from pydantic import BaseModel, ConfigDict, Field


class DailyMathResponse(BaseModel):
    daily_calorie_goal: int
    calories_eaten: int
    calories_burned: int
    daily_calorie_burn_goal: int
    calories_left: int
    calorie_burn_progress: float


class DailyVerseResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    day_of_year: int
    reference: str
    verse_text: str
    theme: str


class WaterAddRequest(BaseModel):
    amount_oz: int = Field(ge=-200, le=200)


class WaterStatusResponse(BaseModel):
    water_oz: int
    water_goal_oz: int
    filled_segments: int


class HomeDashboardResponse(BaseModel):
    greeting_name: str
    streak_count: int
    is_premium: bool
    unread_notifications: int
    daily_math: DailyMathResponse
    water: WaterStatusResponse
    readiness_score: int | None = None
    readiness_label: str | None = None
    daily_verse: DailyVerseResponse | None = None
