# Enterprise Security Rules Demo Runner
Write-Host "Enterprise Security Rules Demo" -ForegroundColor Green
Write-Host "=============================" -ForegroundColor Green

# Check Python
try {
    python --version
    Write-Host "Python found!" -ForegroundColor Green
} catch {
    Write-Host "Python not found - please install Python 3.8+" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Ready to run enterprise security rules demo!" -ForegroundColor Cyan
Write-Host "Repository URL: https://github.com/cmnorotsky/copilot-rules-demo.git" -ForegroundColor Yellow
