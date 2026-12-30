from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.calculations import calculate_readiness
from app.core.database import get_db
from app.models.recover import JournalEntry, ReadinessLog, RecoverySessionLog, SleepLog
from app.models.user import User
from app.schemas.recover import (
    JournalEntryCreate,
    JournalEntryResponse,
    ReadinessCreate,
    ReadinessResponse,
    RecoverySessionCreate,
    RecoverySessionResponse,
    SleepLogCreate,
    SleepLogResponse,
)

router = APIRouter(prefix="/recover", tags=["Recover"])


@router.post("/readiness", response_model=ReadinessResponse)
def submit_readiness(
    payload: ReadinessCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReadinessResponse:
    today = datetime.now(timezone.utc).date()
    result = calculate_readiness(
        sleep_hours=payload.sleep_hours,
        last_meal_three_hours_before_bed=payload.last_meal_three_hours_before_bed,
        soreness_scale=payload.soreness_scale,
        stress_scale=payload.stress_scale,
        gut_scale=payload.gut_scale,
        water_target_met=payload.water_target_met,
    )

    entry = (
        db.query(ReadinessLog)
        .filter(ReadinessLog.user_id == current_user.id, ReadinessLog.log_date == today)
        .first()
    )
    if entry is None:
        entry = ReadinessLog(user_id=current_user.id, log_date=today)
        db.add(entry)

    entry.sleep_hours = payload.sleep_hours
    entry.last_meal_three_hours_before_bed = payload.last_meal_three_hours_before_bed
    entry.soreness_scale = payload.soreness_scale
    entry.stress_scale = payload.stress_scale
    entry.gut_scale = payload.gut_scale
    entry.water_target_met = payload.water_target_met
    entry.total_score = result.total_score
    entry.label = result.label
    entry.short_tip = result.short_tip
    db.commit()
    db.refresh(entry)
    return ReadinessResponse.model_validate(entry)


@router.get("/readiness/today", response_model=ReadinessResponse | None)
def get_today_readiness(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReadinessResponse | None:
    today = datetime.now(timezone.utc).date()
    entry = (
        db.query(ReadinessLog)
        .filter(ReadinessLog.user_id == current_user.id, ReadinessLog.log_date == today)
        .first()
    )
    return ReadinessResponse.model_validate(entry) if entry else None


@router.post("/sleep", response_model=SleepLogResponse, status_code=status.HTTP_201_CREATED)
def log_sleep(
    payload: SleepLogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SleepLogResponse:
    entry = SleepLog(
        user_id=current_user.id,
        hours=payload.hours,
        quality=payload.quality,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return SleepLogResponse.model_validate(entry)


@router.get("/sleep", response_model=list[SleepLogResponse])
def get_sleep_logs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[SleepLogResponse]:
    logs = (
        db.query(SleepLog)
        .filter(SleepLog.user_id == current_user.id)
        .order_by(SleepLog.created_at.desc())
        .limit(30)
        .all()
    )
    return [SleepLogResponse.model_validate(item) for item in logs]


@router.post("/journal", response_model=JournalEntryResponse, status_code=status.HTTP_201_CREATED)
def create_journal_entry(
    payload: JournalEntryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> JournalEntryResponse:
    entry = JournalEntry(
        user_id=current_user.id,
        title=payload.title,
        mood_emoji_index=payload.mood_emoji_index,
        reflection=payload.reflection,
        gratitude=payload.gratitude,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return JournalEntryResponse.model_validate(entry)


@router.get("/journal", response_model=list[JournalEntryResponse])
def list_journal_entries(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[JournalEntryResponse]:
    entries = (
        db.query(JournalEntry)
        .filter(JournalEntry.user_id == current_user.id)
        .order_by(JournalEntry.created_at.desc())
        .limit(50)
        .all()
    )
    return [JournalEntryResponse.model_validate(item) for item in entries]


@router.delete("/journal/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_journal_entry(
    entry_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    entry = db.get(JournalEntry, entry_id)
    if not entry or entry.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Journal entry not found")
    db.delete(entry)
    db.commit()


@router.post("/sessions", response_model=RecoverySessionResponse, status_code=status.HTTP_201_CREATED)
def log_recovery_session(
    payload: RecoverySessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RecoverySessionResponse:
    entry = RecoverySessionLog(
        user_id=current_user.id,
        session_type=payload.session_type,
        title=payload.title,
        duration_minutes=payload.duration_minutes,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return RecoverySessionResponse.model_validate(entry)
