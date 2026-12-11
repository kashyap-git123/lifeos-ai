$ErrorActionPreference='Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
python -m venv .venv
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -e '.[dev]'
if(-not(Test-Path .env)){Copy-Item .env.example .env;Write-Host 'Set LIFEOS_INTERNAL_API_TOKEN in .env before starting.'}
