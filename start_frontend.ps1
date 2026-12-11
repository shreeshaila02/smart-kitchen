# SMART KITCHEN - Windows 11 Frontend Startup Script
$ErrorActionPreference = "Stop"
Set-Location -Path (Join-Path $PSScriptRoot "frontend")

if (-not (Test-Path ".\node_modules")) {
    Write-Host "Installing Node.js dependencies..." -ForegroundColor Cyan
    npm install
}

Write-Host "Starting SMART KITCHEN Vite dev server at http://localhost:5173 ..." -ForegroundColor Green
npm run dev
