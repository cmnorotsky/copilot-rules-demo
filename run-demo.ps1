# Enterprise Security Rules Demo Runner for Windows PowerShell

Write-Host "🔒 Enterprise Security Rules Repository Demo" -ForegroundColor Green
Write-Host "=============================================" -ForegroundColor Green
Write-Host ""

# Check if Python is available
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Yellow
} catch {
    Write-Host "❌ Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.8+ from https://python.org" -ForegroundColor Red
    exit 1
}

# Run the installation script
Write-Host "🚀 Running installation..." -ForegroundColor Cyan
try {
    & ".\install.ps1"
} catch {
    Write-Host "❌ Installation failed: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "🎬 Starting demo..." -ForegroundColor Cyan
Write-Host ""

# Run the demo
try {
    python demo.py
} catch {
    Write-Host "❌ Demo failed to start: $($_.Exception.Message)" -ForegroundColor Red
    Write-Host ""
    Write-Host "💡 You can still explore the repository manually:" -ForegroundColor Yellow
    Write-Host "   • Check README.md for complete documentation" -ForegroundColor White
    Write-Host "   • Review secure_coding/ for security guidelines" -ForegroundColor White  
    Write-Host "   • Examine semgrep/rules.yaml for static analysis rules" -ForegroundColor White
    Write-Host "   • Look at integrations/ for CI/CD examples" -ForegroundColor White
    Write-Host ""
    Write-Host "🔧 To manually start the API server:" -ForegroundColor Yellow
    Write-Host "   venv\Scripts\Activate.ps1" -ForegroundColor White
    Write-Host "   python api\rest_api.py" -ForegroundColor White
}

Write-Host ""
Write-Host "📚 Key Features of this Repository:" -ForegroundColor Cyan
Write-Host "   ✅ Centralized security rules and standards" -ForegroundColor White
Write-Host "   ✅ REST API for rule consumption by other apps" -ForegroundColor White
Write-Host "   ✅ Language-specific security guidelines" -ForegroundColor White
Write-Host "   ✅ Static analysis rules (Semgrep)" -ForegroundColor White
Write-Host "   ✅ Linting configurations" -ForegroundColor White
Write-Host "   ✅ CI/CD integration examples" -ForegroundColor White
Write-Host "   ✅ Client libraries for easy integration" -ForegroundColor White
Write-Host ""

Write-Host "🎯 Repository Structure:" -ForegroundColor Cyan
Write-Host "   📁 api/ - Core API functionality and REST endpoints" -ForegroundColor White
Write-Host "   📁 client/ - Client libraries for consuming applications" -ForegroundColor White
Write-Host "   📁 secure_coding/ - Language-specific security guidelines" -ForegroundColor White
Write-Host "   📁 semgrep/ - Static analysis security rules" -ForegroundColor White
Write-Host "   📁 linters/ - Linting configurations for different languages" -ForegroundColor White
Write-Host "   📁 integrations/ - CI/CD integration examples and templates" -ForegroundColor White
Write-Host ""

Write-Host "🔗 How Other Apps Can Use This Repository:" -ForegroundColor Cyan
Write-Host ""
Write-Host "   1. 🌐 Via REST API:" -ForegroundColor Yellow
Write-Host "      curl http://your-api-url/api/v1/copilot/instructions?language=python" -ForegroundColor Gray
Write-Host ""
Write-Host "   2. 📦 Via Client Library:" -ForegroundColor Yellow
Write-Host "      python security_rules_client.py --action setup-pre-commit" -ForegroundColor Gray
Write-Host ""
Write-Host "   3. 🔧 Direct Integration:" -ForegroundColor Yellow
Write-Host "      git submodule add https://github.com/your-org/security-rules.git" -ForegroundColor Gray
Write-Host ""
Write-Host "   4. 🚀 CI/CD Integration:" -ForegroundColor Yellow
Write-Host "      # Add security scan step to your pipeline using examples in integrations/" -ForegroundColor Gray
Write-Host ""

Write-Host "💡 Pro Tips for Enterprise Usage:" -ForegroundColor Cyan
Write-Host "   • Deploy the API server to a central infrastructure" -ForegroundColor White
Write-Host "   • Use the client library in pre-commit hooks" -ForegroundColor White
Write-Host "   • Integrate security scans into all CI/CD pipelines" -ForegroundColor White
Write-Host "   • Customize rules in semgrep/rules.yaml for your needs" -ForegroundColor White
Write-Host "   • Train development teams on the security guidelines" -ForegroundColor White
Write-Host "   • Monitor compliance through API metrics" -ForegroundColor White
Write-Host ""

Write-Host "📖 Next Steps:" -ForegroundColor Green
Write-Host "   1. Read the complete README.md documentation" -ForegroundColor White
Write-Host "   2. Customize security rules for your organization" -ForegroundColor White
Write-Host "   3. Deploy the API server to your infrastructure" -ForegroundColor White
Write-Host "   4. Integrate with your existing CI/CD pipelines" -ForegroundColor White
Write-Host "   5. Roll out to development teams with proper training" -ForegroundColor White
Write-Host ""

Write-Host "✨ You now have a complete enterprise security rules repository!" -ForegroundColor Green
Write-Host "   This can serve as the master source of security standards for all your applications." -ForegroundColor White