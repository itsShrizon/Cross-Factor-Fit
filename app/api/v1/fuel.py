from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.api.v1.profile import _build_profile_response, _get_or_create_profile
from app.core.calculations import (
    Gender,
    NutritionFocus,
    calculate_nutrition_targets,
    calculate_portions,
)
from app.core.database import get_db
from app.models.fuel import FoodItem, FoodLog, MealPlanPreference, Recipe
from app.models.user import User
from app.schemas.fuel import (
    DietPlanUpdateRequest,
    FoodItemResponse,
    FoodLogCreate,
    FoodLogResponse,
    FoodScanRequest,
    NutritionTargetsResponse,
    RecipeResponse,
)

router = APIRouter(prefix="/fuel", tags=["Fuel"])


@router.get("/foods/search", response_model=list[FoodItemResponse])
def search_foods(q: str = "", db: Session = Depends(get_db)) -> list[FoodItemResponse]:
    query = db.query(FoodItem)
    if q.strip():
        query = query.filter(FoodItem.name.ilike(f"%{q.strip()}%"))
    return [FoodItemResponse.model_validate(item) for item in query.limit(30).all()]


@router.post("/foods/scan", response_model=FoodItemResponse)
def scan_food(payload: FoodScanRequest, db: Session = Depends(get_db)) -> FoodItemResponse:
    if payload.barcode:
        item = db.query(FoodItem).filter(FoodItem.barcode == payload.barcode.strip()).first()
        if item:
            return FoodItemResponse.model_validate(item)
    if payload.query:
        item = db.query(FoodItem).filter(FoodItem.name.ilike(f"%{payload.query.strip()}%")).first()
        if item:
            return FoodItemResponse.model_validate(item)
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Food item not found")


@router.post("/logs", response_model=FoodLogResponse, status_code=status.HTTP_201_CREATED)
def log_food(
    payload: FoodLogCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> FoodLogResponse:
    entry = FoodLog(
        user_id=current_user.id,
        meal_type=payload.meal_type,
        food_name=payload.food_name,
        calories=payload.calories,
        protein_grams=payload.protein_grams,
        carbs_grams=payload.carbs_grams,
        fat_grams=payload.fat_grams,
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return FoodLogResponse.model_validate(entry)


@router.get("/logs", response_model=list[FoodLogResponse])
def get_food_logs(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[FoodLogResponse]:
    logs = (
        db.query(FoodLog)
        .filter(FoodLog.user_id == current_user.id)
        .order_by(FoodLog.date.desc())
        .limit(100)
        .all()
    )
    return [FoodLogResponse.model_validate(item) for item in logs]


@router.delete("/logs/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_food_log(
    log_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    entry = db.get(FoodLog, log_id)
    if not entry or entry.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Food log not found")
    db.delete(entry)
    db.commit()


@router.get("/recipes", response_model=list[RecipeResponse])
def list_recipes(meal_type: str | None = None, db: Session = Depends(get_db)) -> list[RecipeResponse]:
    query = db.query(Recipe)
    if meal_type:
        query = query.filter(Recipe.meal_type.ilike(meal_type))
    return [RecipeResponse.model_validate(r) for r in query.all()]


@router.get("/recipes/{recipe_id}", response_model=RecipeResponse)
def get_recipe(recipe_id: str, db: Session = Depends(get_db)) -> RecipeResponse:
    recipe = db.get(Recipe, recipe_id)
    if not recipe:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Recipe not found")
    return RecipeResponse.model_validate(recipe)


@router.get("/targets", response_model=NutritionTargetsResponse)
def get_nutrition_targets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> NutritionTargetsResponse:
    profile = _get_or_create_profile(db, current_user)
    profile_data = _build_profile_response(current_user, profile)
    pref = db.get(MealPlanPreference, current_user.id)
    meals_per_day = pref.meals_per_day if pref else 3

    gender = Gender(profile.gender) if profile.gender in ("male", "female") else Gender.male
    try:
        focus = NutritionFocus(profile.nutrition_focus)
    except ValueError:
        focus = NutritionFocus.standard

    targets = calculate_nutrition_targets(
        daily_calories=profile_data.daily_calorie_goal,
        focus=focus,
        gender=gender,
        custom_macro_pcts=(
            profile.macro_protein_pct,
            profile.macro_carbs_pct,
            profile.macro_fat_pct,
        ),
    )
    portions = calculate_portions(
        total_protein_grams=targets.protein_grams,
        total_carbs_grams=targets.carbs_grams,
        total_fat_grams=targets.fat_grams,
        meals_per_day=meals_per_day,
    )

    return NutritionTargetsResponse(
        total_calories=targets.total_calories,
        protein_grams=targets.protein_grams,
        carbs_grams=targets.carbs_grams,
        fat_grams=targets.fat_grams,
        sodium_cap_mg=targets.sodium_cap_mg,
        potassium_target_mg=targets.potassium_target_mg,
        fiber_target_g=targets.fiber_target_g,
        fluid_target_fl_oz=targets.fluid_target_fl_oz,
        lean_meat_fish_oz=portions.lean_meat_fish_oz,
        whole_grains_tubers_cups=portions.whole_grains_tubers_cups,
        olive_oil_tbsp=portions.olive_oil_tbsp,
        avocado_fraction=portions.avocado_fraction,
        fibrous_greens_cups=portions.fibrous_greens_cups,
    )


@router.put("/diet-plan", response_model=NutritionTargetsResponse)
def update_diet_plan(
    payload: DietPlanUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> NutritionTargetsResponse:
    profile = _get_or_create_profile(db, current_user)
    profile.nutrition_focus = payload.nutrition_focus

    pref = db.get(MealPlanPreference, current_user.id)
    if pref is None:
        pref = MealPlanPreference(user_id=current_user.id)
        db.add(pref)
    pref.meals_per_day = payload.meals_per_day
    pref.nutrition_focus = payload.nutrition_focus
    pref.diet_type = payload.diet_type
    db.commit()

    return get_nutrition_targets(current_user=current_user, db=db)
