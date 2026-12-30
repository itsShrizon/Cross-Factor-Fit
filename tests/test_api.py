from collections.abc import Generator
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.database import Base, get_db
from app.main import app
from app.seed import seed_catalog

TEST_DB_URL = "sqlite:///./test_cross_factor_fit.db"
test_engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


def override_get_db() -> Generator[Session, None, None]:
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="module")
def client() -> Generator[TestClient, None, None]:
    Base.metadata.drop_all(bind=test_engine)
    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()
    try:
        seed_catalog(db)
    finally:
        db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)


def _auth_headers(client: TestClient, email: str = "athlete@example.com") -> dict[str, str]:
    resp = client.post(
        "/api/v1/auth/signup",
        json={"email": email, "password": "Password123!", "nickname": "Ayaan"},
    )
    if resp.status_code == 409:
        resp = client.post(
            "/api/v1/auth/login",
            json={"email": email, "password": "Password123!"},
        )
    assert resp.status_code in (200, 201), resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health(client: TestClient) -> None:
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_auth_signup_verify_login_and_me(client: TestClient) -> None:
    signup = client.post(
        "/api/v1/auth/signup",
        json={"email": "verify@example.com", "password": "Secret123!", "nickname": "Enam"},
    )
    assert signup.status_code == 201
    code = signup.json()["verification_code_hint"]
    token = signup.json()["access_token"]

    verify = client.post("/api/v1/auth/verify-email", json={"email": "verify@example.com", "code": code})
    assert verify.status_code == 200

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["is_verified"] is True
    assert me.json()["nickname"] == "Enam"


def test_profile_and_calculations(client: TestClient) -> None:
    headers = _auth_headers(client)
    res = client.put(
        "/api/v1/profile",
        headers=headers,
        json={"weight_pounds": 170.0, "height_inches": 70, "fitness_goal": "fatLoss"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["bmi"] == 24.4
    assert data["daily_calorie_goal"] >= 1500

    macro_res = client.put(
        "/api/v1/profile/macros",
        headers=headers,
        json={"protein_pct": 30, "carbs_pct": 40, "fat_pct": 30},
    )
    assert macro_res.status_code == 200
    assert macro_res.json()["macro_protein_pct"] == 30

    weight_res = client.post("/api/v1/profile/weight", headers=headers, json={"weight_pounds": 168.5})
    assert weight_res.status_code == 201


def test_train_fuel_recover_and_dashboard(client: TestClient) -> None:
    headers = _auth_headers(client)

    # Train
    workouts = client.get("/api/v1/train/workouts")
    assert workouts.status_code == 200
    assert len(workouts.json()) >= 1

    wk_log = client.post(
        "/api/v1/train/logs",
        headers=headers,
        json={"workout_type": "Strength", "duration_minutes": 45, "met_value": 6.0},
    )
    assert wk_log.status_code == 201
    assert wk_log.json()["calories_burned"] > 0

    coach = client.post(
        "/api/v1/train/ai-coach/generate",
        headers=headers,
        json={"focus_area": "Upper Body", "duration_minutes": 30, "intensity": "High"},
    )
    assert coach.status_code == 201
    assert len(coach.json()["generated_plan"]) == 4

    # Fuel
    foods = client.get("/api/v1/fuel/foods/search?q=Chicken")
    assert foods.status_code == 200
    assert len(foods.json()) >= 1

    food_log = client.post(
        "/api/v1/fuel/logs",
        headers=headers,
        json={
            "meal_type": "Lunch",
            "food_name": "Grilled Chicken Breast",
            "calories": 280,
            "protein_grams": 52,
            "carbs_grams": 0,
            "fat_grams": 6,
        },
    )
    assert food_log.status_code == 201

    targets = client.get("/api/v1/fuel/targets", headers=headers)
    assert targets.status_code == 200
    assert targets.json()["protein_grams"] > 0

    # Recover
    readiness = client.post(
        "/api/v1/recover/readiness",
        headers=headers,
        json={
            "sleep_hours": 8.0,
            "last_meal_three_hours_before_bed": True,
            "soreness_scale": 1,
            "stress_scale": 1,
            "gut_scale": 1,
            "water_target_met": True,
        },
    )
    assert readiness.status_code == 200
    assert readiness.json()["total_score"] == 100
    assert readiness.json()["label"] == "Ready"

    journal = client.post(
        "/api/v1/recover/journal",
        headers=headers,
        json={"title": "Strong Morning", "mood_emoji_index": 4, "reflection": "Felt energized", "gratitude": "Family"},
    )
    assert journal.status_code == 201

    # Home water & dashboard
    water = client.post("/api/v1/home/water", headers=headers, json={"amount_oz": 16})
    assert water.status_code == 200
    assert water.json()["water_oz"] == 16

    dash = client.get("/api/v1/home/dashboard", headers=headers)
    assert dash.status_code == 200
    assert dash.json()["daily_math"]["calories_eaten"] >= 280
    assert dash.json()["readiness_score"] == 100


def test_notifications_and_subscription(client: TestClient) -> None:
    headers = _auth_headers(client)

    inbox = client.get("/api/v1/notifications", headers=headers)
    assert inbox.status_code == 200
    assert len(inbox.json()) >= 3

    read_all = client.post("/api/v1/notifications/read-all", headers=headers)
    assert read_all.status_code == 200

    sub = client.post("/api/v1/subscription/subscribe", headers=headers, json={"plan": "yearly"})
    assert sub.status_code == 200
    assert sub.json()["is_premium"] is True
    assert sub.json()["status"] == "active"
