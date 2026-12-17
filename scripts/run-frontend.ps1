# Run the Vite frontend dev server.
. "$PSScriptRoot/common.ps1"
Push-Location frontend
Invoke-Step "Frontend on http://localhost:5173" { npm run dev }
Pop-Location
