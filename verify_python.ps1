# Python Installation Verification Script
Write-Host "🔍 Checking Python Installation..." -ForegroundColor Cyan
Write-Host ""

# Check Python
Write-Host "Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Python is installed: $pythonVersion" -ForegroundColor Green
        
        # Check if version is 3.11+
        $versionMatch = $pythonVersion -match "Python (\d+)\.(\d+)"
        if ($versionMatch) {
            $major = [int]$matches[1]
            $minor = [int]$matches[2]
            if ($major -gt 3 -or ($major -eq 3 -and $minor -ge 11)) {
                Write-Host "✅ Python version is 3.11+ (compatible)" -ForegroundColor Green
            } else {
                Write-Host "⚠️  Python version is below 3.11 (need 3.11+)" -ForegroundColor Yellow
            }
        }
    }
} catch {
    Write-Host "❌ Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "   Please install Python from https://www.python.org/downloads/" -ForegroundColor Yellow
}

Write-Host ""

# Check pip
Write-Host "Checking pip..." -ForegroundColor Yellow
try {
    $pipVersion = pip --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ pip is installed: $pipVersion" -ForegroundColor Green
    }
} catch {
    Write-Host "⚠️  pip not found, but Python might still work" -ForegroundColor Yellow
    Write-Host "   Try: python -m pip --version" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "📝 Next Steps:" -ForegroundColor Cyan
Write-Host "   1. If Python is installed, continue with GenOrchestrator setup" -ForegroundColor White
Write-Host "   2. If not, install Python from https://www.python.org/downloads/" -ForegroundColor White
Write-Host "   3. Make sure to check 'Add Python to PATH' during installation" -ForegroundColor White
