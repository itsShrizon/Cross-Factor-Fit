from datetime import date, datetime, timezone
from uuid import uuid4

from sqlalchemy import JSON, Boolean, Date, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    nickname: Mapped[str] = mapped_column(String(100), nullable=False, default="Athlete")
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    verification_code: Mapped[str | None] = mapped_column(String(12), nullable=True)
    reset_token: Mapped[str | None] = mapped_column(String(64), nullable=True)
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    profile: Mapped["UserProfile | None"] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )
    onboarding: Mapped["OnboardingQuestionnaire | None"] = relationship(
        back_populates="user", uselist=False, cascade="all, delete-orphan"
    )


class UserProfile(Base):
    __tablename__ = "user_profiles"

    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    name: Mapped[str] = mapped_column(String(120), default="Athlete")
    date_of_birth: Mapped[date] = mapped_column(Date, default=date(1998, 4, 12))
    height_inches: Mapped[int] = mapped_column(Integer, default=70)
    weight_pounds: Mapped[float] = mapped_column(Float, default=172.0)
    target_weight_pounds: Mapped[float | None] = mapped_column(Float, nullable=True)
    gender: Mapped[str] = mapped_column(String(20), default="male")
    activity_level: Mapped[str] = mapped_column(String(30), default="moderatelyActive")
    fitness_goal: Mapped[str] = mapped_column(String(30), default="generalFitness")
    body_goal: Mapped[str] = mapped_column(String(30), default="athletic")
    nutrition_focus: Mapped[str] = mapped_column(String(30), default="standard")
    macro_protein_pct: Mapped[int] = mapped_column(Integer, default=34)
    macro_carbs_pct: Mapped[int] = mapped_column(Integer, default=41)
    macro_fat_pct: Mapped[int] = mapped_column(Integer, default=25)
    daily_calorie_burn_goal: Mapped[int] = mapped_column(Integer, default=500)
    water_goal_oz: Mapped[int] = mapped_column(Integer, default=84)
    language: Mapped[str] = mapped_column(String(20), default="English")
    streak_count: Mapped[int] = mapped_column(Integer, default=1)

    user: Mapped["User"] = relationship(back_populates="profile")


class OnboardingQuestionnaire(Base):
    __tablename__ = "onboarding_questionnaires"

    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    primary_goals: Mapped[list[str]] = mapped_column(JSON, default=list)
    equipment_available: Mapped[list[str]] = mapped_column(JSON, default=list)
    workout_days_per_week: Mapped[int] = mapped_column(Integer, default=4)
    session_duration_minutes: Mapped[int] = mapped_column(Integer, default=30)
    cooking_skill: Mapped[str] = mapped_column(String(40), default="Intermediate")
    diet_preference: Mapped[str] = mapped_column(String(60), default="Balanced")
    favorite_cuisines: Mapped[list[str]] = mapped_column(JSON, default=list)
    dislikes: Mapped[list[str]] = mapped_column(JSON, default=list)
    allergies_religion: Mapped[list[str]] = mapped_column(JSON, default=list)
    medical_restrictions: Mapped[list[str]] = mapped_column(JSON, default=list)
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)

    user: Mapped["User"] = relationship(back_populates="onboarding")


class WeightLog(Base):
    __tablename__ = "weight_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    weight_pounds: Mapped[float] = mapped_column(Float, nullable=False)
    logged_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
