from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.api.v1.profile import _get_or_create_profile
from app.core.calculations import calculate_workout_burn
from app.core.database import get_db
from app.models.train import AiCoachSession, Workout, WorkoutLog
from app.models.user import User
from app.schemas.train import (
    AiCoachGenerateRequest,
    AiCoachSessionResponse,
    WorkoutLogCreate,
    WorkoutLogResponse,
    WorkoutResponse,
)

router = APIRouter(prefix="/train", tags=["Train"])


@router.get("/workouts", response_model=list[WorkoutResponse])
def list_workouts(
    category: str | None = None,
    db: Session = Depends(get_db),
) -> list[WorkoutResponse]:
    query = db.query(Workout)
    if category:
        query = query.filter(Workout.category.ilike(category))
    return [WorkoutResponse.model_validate(item) for item in query.all()]


@router.get("/workouts/{workout_id}", response_model=WorkoutResponse)
def get_workout(workout_id: str, db: Session = Depends(get_db)) -> WorkoutResponse:
    workout = db.get(Workout, workout_id)
    if not workout:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workout not found")
    return WorkoutResponse.model_validate(workout)


@router.post("/logs", response_model=WorkoutLogResponse, status_code=status.HTTP_201_CREATED)
def log_workout(
    payload: WorkoutLogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WorkoutLogResponse:
    profile = _get_or_create_profile(db, current_user)
    calories = payload.calories_burned
    if calories is None:
        calories = calculate_workout_burn(
            activity_value=payload.met_value or 6.0,
            weight_lb=profile.weight_pounds,
            duration_minutes=float(payload.duration_minutes),
        )

    entry = WorkoutLog(
        user_id=current_user.id,
        workout_id=payload.workout_id,
        workout_type=payload.workout_type,
        duration_minutes=payload.duration_minutes,
        calories_burned=calories,
        notes=payload.notes,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return WorkoutLogResponse.model_validate(entry)


@router.get("/logs", response_model=list[WorkoutLogResponse])
def get_workout_logs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[WorkoutLogResponse]:
    logs = (
        db.query(WorkoutLog)
        .filter(WorkoutLog.user_id == current_user.id)
        .order_by(WorkoutLog.date.desc())
        .limit(50)
        .all()
    )
    return [WorkoutLogResponse.model_validate(item) for item in logs]


@router.post("/ai-coach/generate", response_model=AiCoachSessionResponse, status_code=status.HTTP_201_CREATED)
def generate_ai_coach_session(
    payload: AiCoachGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AiCoachSessionResponse:
    rest_sec = 45 if payload.intensity.lower() == "high" else 60
    blocks = [
        {"phase": "Warm-Up", "exercise": "Dynamic Mobility & Jumping Jacks", "duration_min": 4},
        {"phase": "Main Block 1", "exercise": f"{payload.focus_area} Compound Circuit", "sets": 3, "rest_sec": rest_sec},
        {"phase": "Main Block 2", "exercise": f"{payload.focus_area} Conditioning Finisher", "sets": 3, "rest_sec": 30},
        {"phase": "Cool-Down", "exercise": "Guided Stretch & Box Breathing", "duration_min": 4},
    ]
    session = AiCoachSession(
        user_id=current_user.id,
        focus_area=payload.focus_area,
        duration_minutes=payload.duration_minutes,
        intensity=payload.intensity,
        voice_coach_enabled=payload.voice_coach_enabled,
        generated_plan=blocks,
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return AiCoachSessionResponse.model_validate(session)
