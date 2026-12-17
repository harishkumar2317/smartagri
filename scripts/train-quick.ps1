# Prepare the sample dataset, run quick training and export the model.
. "$PSScriptRoot/common.ps1"
Invoke-Step "Prepare dataset" { python ml/data/prepare_dataset.py --source auto }
Invoke-Step "Quick training" { python ml/train.py --quick }
Invoke-Step "Export model" { python ml/export_model.py }
