# Cross Factor Fit — FastAPI Backend

FastAPI backend for the `cross_factor_fit` Flutter app.

## Quick Start

```powershell
cd cross_factor_fit_backend
.\.venv\Scripts\activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

- Swagger UI: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

## API Modules (`/api/v1`)
- `auth`: Signup, login (JWT), email verification, forgot/reset/change password, delete account
- `profile`: Profile, BMI & Mifflin-St Jeor calorie calculation, macro targets, weight logs, onboarding questionnaire
- `home`: Daily dashboard (calories, burn progress, water intake, readiness score, daily KJV verse)
- `train`: Workout library, workout logging with MET calorie burn, AI Coach session generator
- `fuel`: Food search & barcode scan, meal logging, recipes, DASH/Diabetic/Standard nutrition targets & portion guide
- `recover`: Daily readiness score, sleep log, private journal, breathing/meditation/mobility session logs
- `notifications`: Inbox, read status, notification preferences
- `subscription`: Free/Monthly/Yearly Go Premium status & management

## Run Tests

```powershell
.\.venv\Scripts\pytest.exe -v
```
