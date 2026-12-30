from datetime import date, datetime, timezone
from uuid import uuid4

from sqlalchemy import JSON, Boolean, Date, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class FoodItem(Base):
    __tablename__ = "food_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    name: Mapped[str] = mapped_column(String(140), nullable=False, index=True)
    brand: Mapped[str | None] = mapped_column(String(100), nullable=True)
    barcode: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    serving_size: Mapped[str] = mapped_column(String(60), default="1 serving")
    calories: Mapped[int] = mapped_column(Integer, nullable=False)
    protein_grams: Mapped[int] = mapped_column(Integer, default=0)
    carbs_grams: Mapped[int] = mapped_column(Integer, default=0)
    fat_grams: Mapped[int] = mapped_column(Integer, default=0)


class FoodLog(Base):
    __tablename__ = "food_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    meal_type: Mapped[str] = mapped_column(String(30), nullable=False)  # Breakfast, Lunch, Dinner, Snack
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, index=True)
    food_name: Mapped[str] = mapped_column(String(140), nullable=False)
    calories: Mapped[int] = mapped_column(Integer, nullable=False)
    protein_grams: Mapped[int] = mapped_column(Integer, default=0)
    carbs_grams: Mapped[int] = mapped_column(Integer, default=0)
    fat_grams: Mapped[int] = mapped_column(Integer, default=0)


class Recipe(Base):
    __tablename__ = "recipes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    title: Mapped[str] = mapped_column(String(140), nullable=False)
    meal_type: Mapped[str] = mapped_column(String(30), default="Dinner")
    prep_minutes: Mapped[int] = mapped_column(Integer, default=20)
    calories: Mapped[int] = mapped_column(Integer, default=450)
    protein_grams: Mapped[int] = mapped_column(Integer, default=35)
    carbs_grams: Mapped[int] = mapped_column(Integer, default=40)
    fat_grams: Mapped[int] = mapped_column(Integer, default=15)
    ingredients: Mapped[list[str]] = mapped_column(JSON, default=list)
    instructions: Mapped[list[str]] = mapped_column(JSON, default=list)
    tags: Mapped[list[str]] = mapped_column(JSON, default=list)
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False)


class MealPlanPreference(Base):
    __tablename__ = "meal_plan_preferences"

    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    meals_per_day: Mapped[int] = mapped_column(Integer, default=3)
    nutrition_focus: Mapped[str] = mapped_column(String(30), default="standard")
    diet_type: Mapped[str] = mapped_column(String(50), default="Balanced")
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow)


class WaterLog(Base):
    __tablename__ = "water_logs"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True)
    log_date: Mapped[date] = mapped_column(Date, default=lambda: datetime.now(timezone.utc).date(), index=True)
    amount_oz: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)
