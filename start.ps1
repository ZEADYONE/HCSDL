param([int]$Port = 8001)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$projectPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $projectPython)) {
    throw 'No local .venv. Run .\setup.ps1 first, or use your configured Python interpreter with: python -m app serve --port 8001'
}
& $projectPython -m app serve --port $Port
