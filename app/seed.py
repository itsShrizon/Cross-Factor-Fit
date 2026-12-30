from sqlalchemy.orm import Session

from app.models.content import KjvVerse, NotificationItem, NotificationPreference, Subscription
from app.models.fuel import FoodItem, MealPlanPreference, Recipe
from app.models.train import Workout


def seed_catalog(db: Session) -> None:
    """Seed global catalog data (KJV verses, workouts, foods, recipes) if empty."""
    if db.query(KjvVerse).count() == 0:
        verses = [
            (1, "Philippians 4:13", "I can do all things through Christ which strengtheneth me.", "Strength"),
            (2, "1 Corinthians 6:19-20", "Know ye not that your body is the temple of the Holy Ghost... therefore glorify God in your body.", "Stewardship"),
            (3, "Isaiah 40:31", "But they that wait upon the LORD shall renew their strength; they shall mount up with wings as eagles.", "Endurance"),
            (4, "Psalm 23:1-3", "The LORD is my shepherd; I shall not want. He restoreth my soul.", "Recovery"),
            (5, "Proverbs 3:5-6", "Trust in the LORD with all thine heart; and lean not unto thine own understanding.", "Purpose"),
            (6, "Joshua 1:9", "Be strong and of a good courage; be not afraid, neither be thou dismayed.", "Courage"),
            (7, "Psalm 139:14", "I will praise thee; for I am fearfully and wonderfully made.", "Identity"),
        ]
        for day, ref, txt, theme in verses:
            db.add(KjvVerse(day_of_year=day, reference=ref, verse_text=txt, theme=theme))

    if db.query(Workout).count() == 0:
        workouts = [
            Workout(
                id="wk_full_body_strength",
                title="Full Body Strength Foundation",
                category="Strength",
                difficulty="Intermediate",
                duration_minutes=35,
                met_value=6.0,
                equipment=["Dumbbells", "Bench"],
                exercises=[
                    {"name": "Goblet Squat", "sets": 3, "reps": "12", "rest_sec": 60},
                    {"name": "Dumbbell Bench Press", "sets": 3, "reps": "10", "rest_sec": 60},
                    {"name": "Bent-Over Dumbbell Row", "sets": 3, "reps": "12", "rest_sec": 60},
                    {"name": "Plank Hold", "sets": 3, "reps": "45s", "rest_sec": 45},
                ],
                is_premium=False,
                description="Balanced compound movements for total-body strength and posture.",
            ),
            Workout(
                id="wk_hiit_metabolic",
                title="Metabolic Torch HIIT",
                category="HIIT",
                difficulty="Advanced",
                duration_minutes=20,
                met_value=8.5,
                equipment=["Bodyweight"],
                exercises=[
                    {"name": "Burpees", "sets": 4, "reps": "40s work / 20s rest", "rest_sec": 20},
                    {"name": "Mountain Climbers", "sets": 4, "reps": "40s work / 20s rest", "rest_sec": 20},
                    {"name": "Jump Squats", "sets": 4, "reps": "40s work / 20s rest", "rest_sec": 20},
                ],
                is_premium=True,
                description="High-intensity intervals to elevate VO2 max and calorie burn.",
            ),
            Workout(
                id="wk_steady_cardio",
                title="Zone 2 Endurance Run",
                category="Cardio",
                difficulty="Beginner",
                duration_minutes=30,
                met_value=7.0,
                equipment=["None"],
                exercises=[
                    {"name": "Brisk Warm-up Walk", "sets": 1, "reps": "5 min", "rest_sec": 0},
                    {"name": "Steady Pace Jog", "sets": 1, "reps": "20 min", "rest_sec": 0},
                    {"name": "Cooldown Walk", "sets": 1, "reps": "5 min", "rest_sec": 0},
                ],
                is_premium=False,
                description="Aerobic base builder that supports heart health and recovery.",
            ),
            Workout(
                id="wk_mobility_flow",
                title="Evening Mobility & Decompress",
                category="Mobility",
                difficulty="Beginner",
                duration_minutes=15,
                met_value=2.8,
                equipment=["Mat"],
                exercises=[
                    {"name": "Cat-Cow Stretch", "sets": 2, "reps": "60s", "rest_sec": 15},
                    {"name": "World's Greatest Stretch", "sets": 2, "reps": "45s/side", "rest_sec": 15},
                    {"name": "Child's Pose Breathing", "sets": 1, "reps": "2 min", "rest_sec": 0},
                ],
                is_premium=False,
                description="Gentle joint mobility to restore range of motion and calm the nervous system.",
            ),
        ]
        db.add_all(workouts)

    if db.query(FoodItem).count() == 0:
        foods = [
            FoodItem(
                id="fd_chicken_breast",
                name="Grilled Chicken Breast",
                brand="Whole Foods",
                barcode="001122334455",
                serving_size="6 oz",
                calories=280,
                protein_grams=52,
                carbs_grams=0,
                fat_grams=6,
            ),
            FoodItem(
                id="fd_salmon_fillet",
                name="Wild Atlantic Salmon",
                brand="Fresh Catch",
                barcode="001122334466",
                serving_size="5 oz",
                calories=290,
                protein_grams=34,
                carbs_grams=0,
                fat_grams=16,
            ),
            FoodItem(
                id="fd_oats",
                name="Rolled Oats",
                brand="Quaker",
                barcode="003000001020",
                serving_size="1 cup cooked",
                calories=150,
                protein_grams=5,
                carbs_grams=27,
                fat_grams=3,
            ),
            FoodItem(
                id="fd_greek_yogurt",
                name="Plain Greek Yogurt 0%",
                brand="Fage",
                barcode="004455667788",
                serving_size="170g",
                calories=90,
                protein_grams=18,
                carbs_grams=5,
                fat_grams=0,
            ),
            FoodItem(
                id="fd_avocado",
                name="Hass Avocado",
                brand="Fresh Produce",
                barcode="009988776655",
                serving_size="1/2 medium",
                calories=120,
                protein_grams=2,
                carbs_grams=6,
                fat_grams=11,
            ),
        ]
        db.add_all(foods)

    if db.query(Recipe).count() == 0:
        recipes = [
            Recipe(
                id="rc_roasted_chicken",
                title="Herb Roasted Chicken & Quinoa Bowl",
                meal_type="Dinner",
                prep_minutes=25,
                calories=520,
                protein_grams=46,
                carbs_grams=44,
                fat_grams=16,
                ingredients=[
                    "6 oz chicken breast",
                    "1/2 cup cooked quinoa",
                    "1.5 cups steamed broccoli",
                    "1 tbsp extra virgin olive oil",
                    "Rosemary, garlic, sea salt",
                ],
                instructions=[
                    "Season chicken breast with rosemary, garlic, and sea salt.",
                    "Roast at 400°F for 20 minutes until internal temp reaches 165°F.",
                    "Serve over warm quinoa with steamed broccoli and drizzled olive oil.",
                ],
                tags=["High Protein", "DASH Friendly", "Gluten Free"],
                is_premium=False,
            ),
            Recipe(
                id="rc_salmon_salad",
                title="Citrus Salmon Power Salad",
                meal_type="Lunch",
                prep_minutes=15,
                calories=460,
                protein_grams=36,
                carbs_grams=22,
                fat_grams=24,
                ingredients=[
                    "5 oz grilled salmon fillet",
                    "2 cups mixed greens",
                    "1/4 avocado, sliced",
                    "Cherry tomatoes & cucumber",
                    "Lemon-olive oil vinaigrette",
                ],
                instructions=[
                    "Sear or grill salmon fillet for 4 minutes per side.",
                    "Toss mixed greens, tomatoes, and cucumber with lemon vinaigrette.",
                    "Top with warm salmon and sliced avocado.",
                ],
                tags=["Omega-3", "Low Carb", "Diabetic Friendly"],
                is_premium=True,
            ),
        ]
        db.add_all(recipes)

    db.commit()


def seed_user_defaults(db: Session, user_id: str) -> None:
    """Create default preferences, subscription, and starter inbox notifications for a new user."""
    db.add(MealPlanPreference(user_id=user_id))
    db.add(NotificationPreference(user_id=user_id))
    db.add(Subscription(user_id=user_id, plan="free", status="inactive"))
    db.add_all(
        [
            NotificationItem(
                user_id=user_id,
                title="Time to weigh in",
                body="Log your weight to keep your trend line accurate.",
                category="Progress",
                is_pro=False,
                unread=True,
            ),
            NotificationItem(
                user_id=user_id,
                title="Readiness check-in",
                body="How did you sleep? Get a score before you train.",
                category="Workouts",
                is_pro=True,
                unread=True,
            ),
            NotificationItem(
                user_id=user_id,
                title="Lunch reminder",
                body="Log your lunch to stay within your daily calories.",
                category="Meals",
                is_pro=True,
                unread=True,
            ),
        ]
    )
