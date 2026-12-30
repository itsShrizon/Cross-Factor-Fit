from datetime import date
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.calculations import (
    ActivityLevel,
    FitnessGoal,
    Gender,
    calculate_bmi,
    calculate_daily_calories,
)
from app.core.database import get_db
from app.models.user import OnboardingQuestionnaire, User, UserProfile, WeightLog
from app.schemas.profile import (
    MacroTargetsUpdateRequest,
    OnboardingResponse,
    OnboardingUpdateRequest,
    ProfileResponse,
    ProfileUpdateRequest,
    WeightLogCreate,
    WeightLogResponse,
)

router = APIRouter(prefix="/profile", tags=["Profile"])


def _compute_age(dob: date) -> int:
    today = date.today()
    pending = (today.month, today.day) < (dob.month, dob.day)
    return max(13, today.year - dob.year - (1 if pending else 0))


def _build_profile_response(user: User, profile: UserProfile) -> ProfileResponse:
    age = _compute_age(profile.date_of_birth)
    gender = Gender(profile.gender) if profile.gender in ("male", "female") else Gender.male
    try:
        activity = ActivityLevel(profile.activity_level)
    except ValueError:
        activity = ActivityLevel.moderately_active
    try:
        goal = FitnessGoal(profile.fitness_goal)
    except ValueError:
        goal = FitnessGoal.general_fitness

    daily_cals = calculate_daily_calories(
        gender=gender,
        age=age,
        height_inches=float(profile.height_inches),
        weight_lb=profile.weight_pounds,
        activity_level=activity,
        goal=goal,
    )
    bmi_res = calculate_bmi(profile.weight_pounds, float(profile.height_inches))

    return ProfileResponse(
        user_id=user.id,
        name=profile.name,
        email=user.email,
        date_of_birth=profile.date_of_birth,
        age=age,
        height_inches=profile.height_inches,
        weight_pounds=profile.weight_pounds,
        target_weight_pounds=profile.target_weight_pounds,
        gender=profile.gender,
        activity_level=profile.activity_level,
        fitness_goal=profile.fitness_goal,
        body_goal=profile.body_goal,
        nutrition_focus=profile.nutrition_focus,
        macro_protein_pct=profile.macro_protein_pct,
        macro_carbs_pct=profile.macro_carbs_pct,
        macro_fat_pct=profile.macro_fat_pct,
        daily_calorie_goal=daily_cals,
        daily_calorie_burn_goal=profile.daily_calorie_burn_goal,
        water_goal_oz=profile.water_goal_oz,
        bmi=bmi_res.bmi,
        bmi_message=bmi_res.message,
        language=profile.language,
        streak_count=profile.streak_count,
    )


def _get_or_create_profile(db: Session, user: User) -> UserProfile:
    profile = db.get(UserProfile, user.id)
    if profile is None:
        profile = UserProfile(user_id=user.id, name=user.nickname)
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


@router.get("", response_model=ProfileResponse)
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProfileResponse:
    profile = _get_or_create_profile(db, current_user)
    return _build_profile_response(current_user, profile)


@router.put("", response_model=ProfileResponse)
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProfileResponse:
    profile = _get_or_create_profile(db, current_user)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    if payload.name:
        current_user.nickname = payload.name
    db.commit()
    db.refresh(profile)
    return _build_profile_response(current_user, profile)


@router.put("/macros", response_model=ProfileResponse)
def update_macros(
    payload: MacroTargetsUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ProfileResponse:
    if payload.protein_pct + payload.carbs_pct + payload.fat_pct != 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Macro percentages must sum to 100",
        )
    profile = _get_or_create_profile(db, current_user)
    profile.macro_protein_pct = payload.protein_pct
    profile.macro_carbs_pct = payload.carbs_pct
    profile.macro_fat_pct = payload.fat_pct
    db.commit()
    db.refresh(profile)
    return _build_profile_response(current_user, profile)


@router.post("/weight", response_model=WeightLogResponse, status_code=status.HTTP_201_CREATED)
def log_weight(
    payload: WeightLogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> WeightLogResponse:
    profile = _get_or_create_profile(db, current_user)
    profile.weight_pounds = payload.weight_pounds
    entry = WeightLog(user_id=current_user.id, weight_pounds=payload.weight_pounds)
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return WeightLogResponse.model_validate(entry)


@router.get("/weight", response_model=list[WeightLogResponse])
def get_weight_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[WeightLogResponse]:
    logs = (
        db.query(WeightLog)
        .filter(WeightLog.user_id == current_user.id)
        .order_by(WeightLog.logged_at.desc())
        .limit(90)
        .all()
    )
    return [WeightLogResponse.model_validate(item) for item in logs]


@router.get("/onboarding", response_model=OnboardingResponse)
def get_onboarding(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OnboardingResponse:
    onboarding = db.get(OnboardingQuestionnaire, current_user.id)
    if onboarding is None:
        onboarding = OnboardingQuestionnaire(user_id=current_user.id)
        db.add(onboarding)
        db.commit()
        db.refresh(onboarding)
    return OnboardingResponse.model_validate(onboarding)


@router.put("/onboarding", response_model=OnboardingResponse)
def update_onboarding(
    payload: OnboardingUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OnboardingResponse:
    onboarding = db.get(OnboardingQuestionnaire, current_user.id)
    if onboarding is None:
        onboarding = OnboardingQuestionnaire(user_id=current_user.id)
        db.add(onboarding)
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(onboarding, field, value)
    db.commit()
    db.refresh(onboarding)
    return OnboardingResponse.model_validate(onboarding)
