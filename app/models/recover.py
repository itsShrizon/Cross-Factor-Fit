from datetime import date, datetime, timezone
from uuid import uuid4

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class ReadinessLog(Base):
    __tablename__ = "readiness_logs"
    __table_args__ = (UniqueConstraint("user_id", "log_date", name="uq_readiness_user_date"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    log_date: Mapped[date] = mapped_column(Date, default=lambda: datetime.now(timezone.utc).date())
    sleep_hours: Mapped[float] = mapped_column(Float, nullable=False)
    last_meal_three_hours_before_bed: Mapped[bool] = mapped_column(Boolean, default=True)
    soreness_scale: Mapped[int] = mapped_column(Integer, default=2)
    stress_scale: Mapped[int] = mapped_column(Integer, default=2)
    gut_scale: Mapped[int] = mapped_column(Integer, default=2)
    water_target_met: Mapped[bool] = mapped_column(Boolean, default=False)
    total_score: Mapped[int] = mapped_column(Integer, nullable=False)
    label: Mapped[str] = mapped_column(String(30), nullable=False)
    short_tip: Mapped[str] = mapped_column(Text, nullable=False)


class SleepLog(Base):
    __tablename__ = "sleep_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    log_date: Mapped[date] = mapped_column(Date, default=lambda: datetime.now(timezone.utc).date())
    hours: Mapped[float] = mapped_column(Float, nullable=False)
    quality: Mapped[int] = mapped_column(Integer, default=3)  # 1-5
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)


class JournalEntry(Base):
    __tablename__ = "journal_entries"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    mood_emoji_index: Mapped[int] = mapped_column(Integer, default=2)
    reflection: Mapped[str] = mapped_column(Text, default="")
    gratitude: Mapped[str] = mapped_column(Text, default="")


class RecoverySessionLog(Base):
    __tablename__ = "recovery_session_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    session_type: Mapped[str] = mapped_column(String(40), nullable=False)  # breathing, meditation, mobility
    title: Mapped[str] = mapped_column(String(120), nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=5)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
