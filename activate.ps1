# PowerShell activation script for TripSync Backend
Write-Host "Activating TripSync Backend virtual environment..." -ForegroundColor Green
& ".\.venv\Scripts\Activate.ps1"
Write-Host ""
Write-Host "Virtual environment activated!" -ForegroundColor Green
Write-Host "You can now run:" -ForegroundColor Yellow
Write-Host "  python -m uvicorn app.main:app --reload" -ForegroundColor Cyan
Write-Host "  pytest" -ForegroundColor Cyan
Write-Host "  alembic upgrade head" -ForegroundColor Cyan
Write-Host ""