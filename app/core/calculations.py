from dataclasses import dataclass
from enum import Enum


class Gender(str, Enum):
    male = "male"
    female = "female"


class ActivityLevel(str, Enum):
    sedentary = "sedentary"
    lightly_active = "lightlyActive"
    moderately_active = "moderatelyActive"
    very_active = "veryActive"
    elite_athlete = "eliteAthlete"


class FitnessGoal(str, Enum):
    fat_loss = "fatLoss"
    maintain = "maintain"
    muscle_gain = "muscleGain"
    endurance = "endurance"
    general_fitness = "generalFitness"


class NutritionFocus(str, Enum):
    standard = "standard"
    dash = "dash"
    diabetic = "diabetic"


@dataclass(frozen=True)
class NutritionTargetsResult:
    total_calories: int
    protein_grams: int
    carbs_grams: int
    fat_grams: int
    sodium_cap_mg: int
    potassium_target_mg: int
    fiber_target_g: int
    fluid_target_fl_oz: int


@dataclass(frozen=True)
class PortionGuideResult:
    lean_meat_fish_oz: float
    whole_grains_tubers_cups: float
    olive_oil_tbsp: float
    avocado_fraction: float
    fibrous_greens_cups: str


@dataclass(frozen=True)
class BmiResult:
    bmi: float
    message: str


@dataclass(frozen=True)
class ReadinessResult:
    total_score: int
    label: str
    short_tip: str


_ACTIVITY_MULTIPLIERS = {
    ActivityLevel.sedentary: 1.2,
    ActivityLevel.lightly_active: 1.375,
    ActivityLevel.moderately_active: 1.55,
    ActivityLevel.very_active: 1.725,
    ActivityLevel.elite_athlete: 1.9,
}

_NUTRITION_PRESETS = {
    NutritionFocus.standard: (0.34, 0.41, 0.25, 2300),
    NutritionFocus.dash: (0.20, 0.55, 0.25, 1500),
    NutritionFocus.diabetic: (0.30, 0.40, 0.30, 2300),
}

_SCALE_POINTS_20 = {1: 20, 2: 15, 3: 10, 4: 5, 5: 0}
_SCALE_POINTS_10 = {1: 10, 2: 7, 3: 5, 4: 2, 5: 0}


def calculate_daily_calories(
    gender: Gender,
    age: int,
    height_inches: float,
    weight_lb: float,
    activity_level: ActivityLevel,
    goal: FitnessGoal,
) -> int:
    """Calculate daily calorie goal using Mifflin-St Jeor BMR + activity multiplier."""
    weight_kg = weight_lb * 0.4536
    height_cm = height_inches * 2.54

    bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + (5 if gender == Gender.male else -161)
    tdee = bmr * _ACTIVITY_MULTIPLIERS[activity_level]

    if goal == FitnessGoal.fat_loss:
        tdee -= 500
    elif goal == FitnessGoal.muscle_gain:
        tdee += 300

    floor = 1500 if gender == Gender.male else 1200
    return max(floor, round(tdee))


def calculate_nutrition_targets(
    daily_calories: int,
    focus: NutritionFocus,
    gender: Gender,
    custom_macro_pcts: tuple[int, int, int] | None = None,
) -> NutritionTargetsResult:
    """Calculate macro grams and micronutrient targets for Standard, DASH, or Diabetic focus."""
    protein_pct, carbs_pct, fat_pct, sodium_cap = _NUTRITION_PRESETS[focus]
    if custom_macro_pcts is not None:
        p, c, f = custom_macro_pcts
        if p + c + f == 100:
            protein_pct, carbs_pct, fat_pct = p / 100.0, c / 100.0, f / 100.0

    if focus == NutritionFocus.dash:
        potassium_target = 4700
        fiber_target = 40
    elif focus == NutritionFocus.diabetic:
        potassium_target = 3400 if gender == Gender.male else 2600
        fiber_target = 40
    else:
        potassium_target = 3400 if gender == Gender.male else 2600
        fiber_target = 38 if gender == Gender.male else 25

    fluid_target = 122 if gender == Gender.male else 91

    return NutritionTargetsResult(
        total_calories=daily_calories,
        protein_grams=round((daily_calories * protein_pct) / 4),
        carbs_grams=round((daily_calories * carbs_pct) / 4),
        fat_grams=round((daily_calories * fat_pct) / 9),
        sodium_cap_mg=sodium_cap,
        potassium_target_mg=potassium_target,
        fiber_target_g=fiber_target,
        fluid_target_fl_oz=fluid_target,
    )


def calculate_workout_burn(activity_value: float, weight_lb: float, duration_minutes: float) -> int:
    """Calories = MET activity value * weight (kg) * hours."""
    weight_kg = weight_lb * 0.4536
    hours = duration_minutes / 60.0
    return round(activity_value * weight_kg * hours)


def calculate_portions(
    total_protein_grams: int,
    total_carbs_grams: int,
    total_fat_grams: int,
    meals_per_day: int = 3,
) -> PortionGuideResult:
    """Calculate per-meal food portion guide."""
    meals = max(1, meals_per_day)
    meat_oz = round((total_protein_grams / meals) / 7.0, 1)
    grains_cups = round((total_carbs_grams / meals) / 40.0, 1)
    oil_tbsp = round((total_fat_grams / meals) / 14.0, 1)
    avocado = round((oil_tbsp * 0.18) * 4) / 4.0

    return PortionGuideResult(
        lean_meat_fish_oz=meat_oz,
        whole_grains_tubers_cups=grains_cups,
        olive_oil_tbsp=oil_tbsp,
        avocado_fraction=avocado if avocado > 0 else 0.25,
        fibrous_greens_cups="1.5 to 2 cups",
    )


def calculate_bmi(weight_lb: float, height_inches: float) -> BmiResult:
    """Calculate BMI and supportive guidance message."""
    bmi = (703 * weight_lb) / (height_inches * height_inches)
    rounded_bmi = round(bmi, 1)

    if bmi < 18.5:
        message = "Let's build strength and fuel your body well together."
    elif bmi <= 24.9:
        message = "You're in a healthy range. Keep up the great work."
    elif bmi <= 29.9:
        message = "Every step counts. Let's keep moving forward together."
    else:
        message = "Let's work to improve that together, one day at a time. You've got this."

    return BmiResult(bmi=rounded_bmi, message=message)


def calculate_readiness(
    sleep_hours: float,
    last_meal_three_hours_before_bed: bool,
    soreness_scale: int,
    stress_scale: int,
    gut_scale: int,
    water_target_met: bool,
) -> ReadinessResult:
    """Calculate daily readiness score out of 100."""
    score = 0
    if sleep_hours >= 7.0:
        score += 30
    elif sleep_hours >= 6.0:
        score += 22
    elif sleep_hours >= 5.0:
        score += 14
    else:
        score += 6

    score += 10 if last_meal_three_hours_before_bed else 4
    score += _SCALE_POINTS_20.get(soreness_scale, 10)
    score += _SCALE_POINTS_20.get(stress_scale, 10)
    score += _SCALE_POINTS_10.get(gut_scale, 5)
    if water_target_met:
        score += 10

    if score >= 75:
        label = "Ready"
        tip = "Your body is primed for optimal performance today. Keep hydrating and stay consistent!"
    elif score >= 50:
        label = "Steady"
        tip = "Good baseline recovery. Maintain a steady pace and prioritize protein and sleep tonight."
    else:
        label = "Take it easy"
        tip = "Prioritize gentle mobility, deep breathing, and restorative rest today."

    return ReadinessResult(total_score=score, label=label, short_tip=tip)
