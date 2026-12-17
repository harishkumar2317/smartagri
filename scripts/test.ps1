# Run backend and frontend test suites.
. "$PSScriptRoot/common.ps1"
Push-Location backend
Invoke-Step "Backend tests" { python -m pytest -q }
Pop-Location
Push-Location frontend
Invoke-Step "Frontend tests" { npm test }
Pop-Location
