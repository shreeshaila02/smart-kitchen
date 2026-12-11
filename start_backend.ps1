# SMART KITCHEN - Windows 11 Backend Startup Script
$ErrorActionPreference = "Stop"
Set-Location -Path $PSScriptRoot

if (-not (Test-Path ".\venv\Scripts\Activate.ps1")) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Cyan
    python -m venv venv
}

.\venv\Scripts\Activate.ps1
Write-Host "Starting SMART KITCHEN FastAPI server at http://127.0.0.1:8000 ..." -ForegroundColor Green
uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
