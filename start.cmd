@echo off
echo Starting TripSync Backend Development Server...
echo.

REM Activate virtual environment
call .venv\Scripts\activate.bat

REM Check if .env exists, if not copy from example
if not exist .env (
    echo Creating .env file from template...
    copy .env.example .env
    echo.
    echo IMPORTANT: Please edit .env file with your database credentials before running migrations!
    echo.
    pause
    exit /b 1
)

echo Starting FastAPI development server...
echo API Documentation will be available at: http://localhost:8000/docs
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000