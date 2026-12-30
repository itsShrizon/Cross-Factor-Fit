from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class FoodItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    brand: str | None = None
    barcode: str | None = None
    serving_size: str
    calories: int
    protein_grams: int
    carbs_grams: int
    fat_grams: int


class FoodScanRequest(BaseModel):
    barcode: str | None = None
    query: str | None = None


class FoodLogCreate(BaseModel):
    meal_type: str = Field(pattern="^(Breakfast|Lunch|Dinner|Snack)$")
    food_name: str = Field(min_length=1, max_length=140)
    calories: int = Field(ge=0, le=5000)
    protein_grams: int = Field(default=0, ge=0, le=500)
    carbs_grams: int = Field(default=0, ge=0, le=500)
    fat_grams: int = Field(default=0, ge=0, le=500)


class FoodLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    meal_type: str
    date: datetime
    food_name: str
    calories: int
    protein_grams: int
    carbs_grams: int
    fat_grams: int


class RecipeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    meal_type: str
    prep_minutes: int
    calories: int
    protein_grams: int
    carbs_grams: int
    fat_grams: int
    ingredients: list[str]
    instructions: list[str]
    tags: list[str]
    is_premium: bool


class NutritionTargetsResponse(BaseModel):
    total_calories: int
    protein_grams: int
    carbs_grams: int
    fat_grams: int
    sodium_cap_mg: int
    potassium_target_mg: int
    fiber_target_g: int
    fluid_target_fl_oz: int
    lean_meat_fish_oz: float
    whole_grains_tubers_cups: float
    olive_oil_tbsp: float
    avocado_fraction: float
    fibrous_greens_cups: str


class DietPlanUpdateRequest(BaseModel):
    meals_per_day: int = Field(default=3, ge=1, le=6)
    nutrition_focus: str = Field(default="standard", pattern="^(standard|dash|diabetic)$")
    diet_type: str = Field(default="Balanced", max_length=50)
