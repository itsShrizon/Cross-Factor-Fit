from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class NotificationItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    body: str
    category: str
    is_pro: bool
    unread: bool
    created_at: datetime


class NotificationPreferenceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    push_notifications: bool
    quiet_hours: bool
    workout_reminders: bool
    meal_reminders: bool
    progress_weigh_ins: bool
    offers_updates: bool


class NotificationPreferenceUpdate(BaseModel):
    push_notifications: bool | None = None
    quiet_hours: bool | None = None
    workout_reminders: bool | None = None
    meal_reminders: bool | None = None
    progress_weigh_ins: bool | None = None
    offers_updates: bool | None = None


class SubscribeRequest(BaseModel):
    plan: str = Field(pattern="^(monthly|yearly)$")


class SubscriptionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    plan: str
    status: str
    is_premium: bool
    started_at: datetime | None = None
    expires_at: datetime | None = None
