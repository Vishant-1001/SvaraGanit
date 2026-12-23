# Creates the virtual environment on first use, then starts the app on this computer only.
param([int]$Port = 8000)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path $PSScriptRoot)
if (-not (Test-Path .venv\Scripts\python.exe)) {
    py -3.12 -m venv .venv
    if ($LASTEXITCODE) { throw 'Python 3.12 is needed: https://www.python.org/downloads/' }
    .venv\Scripts\python -m pip install -r requirements.txt
    if ($LASTEXITCODE) { throw 'The packages could not be installed.' }
}
Write-Output "Open http://localhost:$Port  (Ctrl+C stops the server)"
.venv\Scripts\python -m svaraganit --port $Port
