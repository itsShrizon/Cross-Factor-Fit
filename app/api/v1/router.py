from fastapi import APIRouter

from app.api.v1 import auth, fuel, home, notifications, profile, recover, subscription, train

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(profile.router)
api_router.include_router(home.router)
api_router.include_router(train.router)
api_router.include_router(fuel.router)
api_router.include_router(recover.router)
api_router.include_router(notifications.router)
api_router.include_router(subscription.router)
