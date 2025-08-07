@echo off
echo Activating TripSync Backend virtual environment...
call .venv\Scripts\activate.bat
echo.
echo Virtual environment activated!
echo You can now run:
echo   python -m uvicorn app.main:app --reload
echo   pytest
echo   alembic upgrade head
echo.
cmd /k