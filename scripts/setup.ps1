# Install Python and Node dependencies.
. "$PSScriptRoot/common.ps1"
Invoke-Step "ML dependencies" { python -m pip install -r ml/requirements.txt }
Invoke-Step "Backend dependencies" { python -m pip install -r backend/requirements.txt }
Invoke-Step "Frontend dependencies" { Push-Location frontend; npm install; Pop-Location }
