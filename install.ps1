# Enterprise Security Rules API Installation Script for Windows
# This script sets up the necessary dependencies and environment for Windows

Write-Host "Installing Enterprise Security Rules API..." -ForegroundColor Green

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Host "Found Python: $pythonVersion" -ForegroundColor Yellow
} catch {
    Write-Host "Python is not installed. Please install Python 3.8+ from https://python.org" -ForegroundColor Red
    exit 1
}

# Create virtual environment if it doesn't exist
if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& "venv\Scripts\Activate.ps1"

# Install Python dependencies
Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

# Create necessary directories
Write-Host "Creating necessary directories..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path "logs" | Out-Null
New-Item -ItemType Directory -Force -Path "config" | Out-Null

# Copy example configuration
if (-not (Test-Path "config\api.env")) {
    Write-Host "Creating default configuration..." -ForegroundColor Yellow
    @"
# Enterprise Security Rules API Configuration
PORT=5000
DEBUG=false
LOG_LEVEL=INFO
CORS_ORIGINS=*
API_KEY_REQUIRED=false
"@ | Out-File -FilePath "config\api.env" -Encoding UTF8
}

Write-Host ""
Write-Host "Installation complete!" -ForegroundColor Green
Write-Host ""
Write-Host "To start the API server:" -ForegroundColor Cyan
Write-Host "  venv\Scripts\Activate.ps1"
Write-Host "  python api\rest_api.py"
Write-Host ""
Write-Host "API will be available at: http://localhost:5000" -ForegroundColor Cyan
Write-Host "Health check: http://localhost:5000/health" -ForegroundColor Cyan
Write-Host "API documentation: http://localhost:5000/api/v1/rules/summary" -ForegroundColor Cyan