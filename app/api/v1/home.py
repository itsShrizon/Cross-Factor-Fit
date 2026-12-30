from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.api.v1.profile import _build_profile_response, _get_or_create_profile
from app.core.database import get_db
from app.models.content import KjvVerse, NotificationItem
from app.models.fuel import FoodLog, WaterLog
from app.models.recover import ReadinessLog
from app.models.train import WorkoutLog
from app.models.user import User
from app.schemas.home import (
    DailyMathResponse,
    DailyVerseResponse,
    HomeDashboardResponse,
    WaterAddRequest,
    WaterStatusResponse,
)

router = APIRouter(prefix="/home", tags=["Home"])


def _get_today_water_oz(db: Session, user_id: str) -> int:
    today = datetime.now(timezone.utc).date()
    total = (
        db.query(func.coalesce(func.sum(WaterLog.amount_oz), 0))
        .filter(WaterLog.user_id == user_id, WaterLog.log_date == today)
        .scalar()
    )
    return max(0, min(200, int(total or 0)))


@router.get("/dashboard", response_model=HomeDashboardResponse)
def get_dashboard(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> HomeDashboardResponse:
    profile = _get_or_create_profile(db, current_user)
    profile_data = _build_profile_response(current_user, profile)

    today = datetime.now(timezone.utc).date()
    start_of_day = datetime(today.year, today.month, today.day, tzinfo=timezone.utc)

    calories_eaten = int(
        db.query(func.coalesce(func.sum(FoodLog.calories), 0))
        .filter(FoodLog.user_id == current_user.id, FoodLog.date >= start_of_day)
        .scalar()
        or 0
    )
    calories_burned = int(
        db.query(func.coalesce(func.sum(WorkoutLog.calories_burned), 0))
        .filter(WorkoutLog.user_id == current_user.id, WorkoutLog.date >= start_of_day)
        .scalar()
        or 0
    )

    daily_goal = profile_data.daily_calorie_goal
    burn_goal = profile.daily_calorie_burn_goal
    calories_left = daily_goal - calories_eaten + calories_burned
    burn_progress = min(1.0, max(0.0, calories_burned / burn_goal)) if burn_goal > 0 else 0.0

    water_oz = _get_today_water_oz(db, current_user.id)
    water_goal = max(1, profile.water_goal_oz)
    filled_segments = min(10, max(0, round((water_oz / water_goal) * 10)))

    readiness = (
        db.query(ReadinessLog)
        .filter(ReadinessLog.user_id == current_user.id, ReadinessLog.log_date == today)
        .first()
    )

    unread_count = (
        db.query(NotificationItem)
        .filter(NotificationItem.user_id == current_user.id, NotificationItem.unread.is_(True))
        .count()
    )

    day_of_year = today.timetuple().tm_yday
    verse = db.query(KjvVerse).filter(KjvVerse.day_of_year == day_of_year).first()
    if verse is None:
        total_verses = db.query(KjvVerse).count()
        if total_verses > 0:
            verse = db.query(KjvVerse).offset(day_of_year % total_verses).first()

    return HomeDashboardResponse(
        greeting_name=profile.name,
        streak_count=profile.streak_count,
        is_premium=current_user.is_premium,
        unread_notifications=unread_count,
        daily_math=DailyMathResponse(
            daily_calorie_goal=daily_goal,
            calories_eaten=calories_eaten,
            calories_burned=calories_burned,
            daily_calorie_burn_goal=burn_goal,
            calories_left=calories_left,
            calorie_burn_progress=round(burn_progress, 3),
        ),
        water=WaterStatusResponse(
            water_oz=water_oz,
            water_goal_oz=water_goal,
            filled_segments=filled_segments,
        ),
        readiness_score=readiness.total_score if readiness else None,
        readiness_label=readiness.label if readiness else None,
        daily_verse=DailyVerseResponse.model_validate(verse) if verse else None,
    )


@router.post("/water", response_model=WaterStatusResponse)
def add_water(
    payload: WaterAddRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WaterStatusResponse:
    profile = _get_or_create_profile(db, current_user)
    db.add(WaterLog(user_id=current_user.id, amount_oz=payload.amount_oz))
    db.commit()

    water_oz = _get_today_water_oz(db, current_user.id)
    water_goal = max(1, profile.water_goal_oz)
    filled_segments = min(10, max(0, round((water_oz / water_goal) * 10)))
    return WaterStatusResponse(
        water_oz=water_oz,
        water_goal_oz=water_goal,
        filled_segments=filled_segments,
    )
