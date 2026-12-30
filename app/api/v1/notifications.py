from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.content import NotificationItem, NotificationPreference
from app.models.user import User
from app.schemas.content import (
    NotificationItemResponse,
    NotificationPreferenceResponse,
    NotificationPreferenceUpdate,
)

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("", response_model=list[NotificationItemResponse])
def list_notifications(
    category: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[NotificationItemResponse]:
    query = db.query(NotificationItem).filter(NotificationItem.user_id == current_user.id)
    if category and category.lower() != "all":
        query = query.filter(NotificationItem.category.ilike(category))
    items = query.order_by(NotificationItem.created_at.desc()).all()
    return [NotificationItemResponse.model_validate(item) for item in items]


@router.patch("/{notification_id}/read", response_model=NotificationItemResponse)
def mark_read(
    notification_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> NotificationItemResponse:
    item = db.get(NotificationItem, notification_id)
    if not item or item.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    item.unread = False
    db.commit()
    db.refresh(item)
    return NotificationItemResponse.model_validate(item)


@router.post("/read-all")
def mark_all_read(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict[str, int]:
    updated = (
        db.query(NotificationItem)
        .filter(NotificationItem.user_id == current_user.id, NotificationItem.unread.is_(True))
        .update({"unread": False})
    )
    db.commit()
    return {"marked_read": updated}


@router.get("/preferences", response_model=NotificationPreferenceResponse)
def get_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> NotificationPreferenceResponse:
    pref = db.get(NotificationPreference, current_user.id)
    if pref is None:
        pref = NotificationPreference(user_id=current_user.id)
        db.add(pref)
        db.commit()
        db.refresh(pref)
    return NotificationPreferenceResponse.model_validate(pref)


@router.put("/preferences", response_model=NotificationPreferenceResponse)
def update_preferences(
    payload: NotificationPreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> NotificationPreferenceResponse:
    pref = db.get(NotificationPreference, current_user.id)
    if pref is None:
        pref = NotificationPreference(user_id=current_user.id)
        db.add(pref)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(pref, field, value)
    db.commit()
    db.refresh(pref)
    return NotificationPreferenceResponse.model_validate(pref)
