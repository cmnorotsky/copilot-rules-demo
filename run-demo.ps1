# Enterprise Security Rules Demo Runner for Windows PowerShell

Write-Host " Enterprise Security Rules Repository Demo" -ForegroundColor Green
Write-Host "=============================================" -ForegroundColor Green
Write-Host ""

# Check if Python is available
try {
    $pythonVersion = python --version 2>&1
    Write-Host " Python found: $pythonVersion" -ForegroundColor Yellow
} catch {
    Write-Host " Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.8+ from https://python.org" -ForegroundColor Red
    exit 1
}

# Run the installation script
Write-Host " Running installation..." -ForegroundColor Cyan
try {
    & ".\install.ps1"
} catch {
    Write-Host " Installation failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host " Starting demo..." -ForegroundColor Cyan
Write-Host ""

# Run the demo
try {
    python demo.py
} catch {
    Write-Host " Demo failed to start: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host " You can still explore the repository manually:" -ForegroundColor Yellow
    Write-Host "    Check README.md for complete documentation" -ForegroundColor White
    Write-Host "    Review secure_coding/ for security guidelines" -ForegroundColor White  
    Write-Host "    Examine semgrep/rules.yaml for static analysis rules" -ForegroundColor White
    Write-Host "    Look at integrations/ for CI/CD examples" -ForegroundColor White
    Write-Host ""
    Write-Host " To manually start the API server:" -ForegroundColor Yellow
    Write-Host "   venv\Scripts\Activate.ps1" -ForegroundColor White
    Write-Host "   python api\rest_api.py" -ForegroundColor White
}

Write-Host ""
Write-Host " Repository Features:" -ForegroundColor Cyan
Write-Host "    Centralized security rules and standards" -ForegroundColor White
Write-Host "    REST API for rule consumption by other apps" -ForegroundColor White
Write-Host "    Language-specific security guidelines" -ForegroundColor White
Write-Host "    Static analysis rules (Semgrep)" -ForegroundColor White
Write-Host ""

Write-Host " Integration Methods:" -ForegroundColor Cyan
Write-Host "   1. REST API: Call endpoints for real-time rules" -ForegroundColor White
Write-Host "   2. Client Library: Use Python client for automation" -ForegroundColor White
Write-Host "   3. Git Submodule: Include as dependency" -ForegroundColor White
Write-Host "   4. Direct Download: Get rules files directly" -ForegroundColor White
Write-Host ""

Write-Host " Next Steps:" -ForegroundColor Green
Write-Host "   1. Read the complete README.md documentation" -ForegroundColor White
Write-Host "   2. Customize security rules for your organization" -ForegroundColor White
Write-Host "   3. Deploy the API server to your infrastructure" -ForegroundColor White
Write-Host "   4. Integrate with your existing CI/CD pipelines" -ForegroundColor White
Write-Host ""

Write-Host " Enterprise security rules repository ready!" -ForegroundColor Green
Write-Host "This serves as the master source for all application security standards." -ForegroundColor White
