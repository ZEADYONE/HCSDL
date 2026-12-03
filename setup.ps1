param([switch]$SkipInstall)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$projectPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $projectPython)) {
    & py -3.14 -m venv (Join-Path $PSScriptRoot '.venv')
    if ($LASTEXITCODE -ne 0) { throw 'Python3.14 is required; install it or create .venv manually.' }
}
if (-not $SkipInstall) {
    & $projectPython -m pip install -r requirements.lock.txt
    if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed.' }
}
if (-not (Test-Path -LiteralPath '.env')) {
    Copy-Item -LiteralPath '.env.example' -Destination '.env'
    Write-Host 'Edit DATABASE_URL in .env, then run init-db and restore.'
    exit 0
}
& $projectPython -m app init-db
if ($LASTEXITCODE -ne 0) { throw 'Database initialization failed; inspect DATABASE_URL in .env.' }
& $projectPython -m app check
Write-Host 'If database is empty: .\.venv\Scripts\python.exe -m app restore'
Write-Host 'Start web/API: .\start.ps1'
