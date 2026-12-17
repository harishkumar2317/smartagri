# Run the FastAPI backend with auto-reload.
. "$PSScriptRoot/common.ps1"
Push-Location backend
Invoke-Step "Backend on http://localhost:8000" { python -m uvicorn app.main:app --reload --port 8000 }
Pop-Location
