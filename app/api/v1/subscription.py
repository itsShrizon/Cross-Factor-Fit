from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.content import Subscription
from app.models.user import User
from app.schemas.content import SubscribeRequest, SubscriptionResponse

router = APIRouter(prefix="/subscription", tags=["Subscription"])


@router.get("/status", response_model=SubscriptionResponse)
def get_subscription_status(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SubscriptionResponse:
    sub = db.query(Subscription).filter(Subscription.user_id == current_user.id).first()
    if sub is None:
        sub = Subscription(user_id=current_user.id, plan="free", status="inactive")
        db.add(sub)
        db.commit()
        db.refresh(sub)

    return SubscriptionResponse(
        plan=sub.plan,
        status=sub.status,
        is_premium=current_user.is_premium,
        started_at=sub.started_at,
        expires_at=sub.expires_at,
    )


@router.post("/subscribe", response_model=SubscriptionResponse)
def subscribe(
    payload: SubscribeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SubscriptionResponse:
    now = datetime.now(timezone.utc)
    days = 365 if payload.plan == "yearly" else 30
    sub = db.query(Subscription).filter(Subscription.user_id == current_user.id).first()
    if sub is None:
        sub = Subscription(user_id=current_user.id)
        db.add(sub)

    sub.plan = payload.plan
    sub.status = "active"
    sub.started_at = now
    sub.expires_at = now + timedelta(days=days)
    current_user.is_premium = True
    db.commit()
    db.refresh(sub)

    return SubscriptionResponse(
        plan=sub.plan,
        status=sub.status,
        is_premium=current_user.is_premium,
        started_at=sub.started_at,
        expires_at=sub.expires_at,
    )


@router.post("/cancel", response_model=SubscriptionResponse)
def cancel_subscription(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SubscriptionResponse:
    sub = db.query(Subscription).filter(Subscription.user_id == current_user.id).first()
    if sub is None:
        sub = Subscription(user_id=current_user.id, plan="free", status="inactive")
        db.add(sub)
    else:
        sub.status = "cancelled"
    current_user.is_premium = False
    db.commit()
    db.refresh(sub)

    return SubscriptionResponse(
        plan=sub.plan,
        status=sub.status,
        is_premium=current_user.is_premium,
        started_at=sub.started_at,
        expires_at=sub.expires_at,
    )
