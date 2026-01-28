# PowerShell script to clean up repository before committing
# Removes files that shouldn't be checked into version control

Write-Host "🧹 Cleaning up repository..." -ForegroundColor Cyan
Write-Host ""

$removed = @()
$skipped = @()

# Remove .env file if it exists
if (Test-Path .env) {
    Write-Host "Removing .env file..." -ForegroundColor Yellow
    Remove-Item .env -Force
    $removed += ".env"
}

# Remove __pycache__ directories
Write-Host "Removing __pycache__ directories..." -ForegroundColor Yellow
Get-ChildItem -Recurse -Directory -Filter "__pycache__" | ForEach-Object {
    Write-Host "  Removing $($_.FullName)" -ForegroundColor Gray
    Remove-Item $_.FullName -Recurse -Force
    $removed += $_.FullName
}

# Remove .pyc files
Write-Host "Removing .pyc files..." -ForegroundColor Yellow
Get-ChildItem -Recurse -File -Filter "*.pyc" | ForEach-Object {
    Write-Host "  Removing $($_.FullName)" -ForegroundColor Gray
    Remove-Item $_.FullName -Force
    $removed += $_.FullName
}

# Remove .pyo files
Write-Host "Removing .pyo files..." -ForegroundColor Yellow
Get-ChildItem -Recurse -File -Filter "*.pyo" | ForEach-Object {
    Write-Host "  Removing $($_.FullName)" -ForegroundColor Gray
    Remove-Item $_.FullName -Force
    $removed += $_.FullName
}

# Remove .DS_Store files (macOS)
Write-Host "Removing .DS_Store files..." -ForegroundColor Yellow
Get-ChildItem -Recurse -File -Filter ".DS_Store" | ForEach-Object {
    Write-Host "  Removing $($_.FullName)" -ForegroundColor Gray
    Remove-Item $_.FullName -Force
    $removed += $_.FullName
}

# Remove log files
Write-Host "Removing .log files..." -ForegroundColor Yellow
Get-ChildItem -Recurse -File -Filter "*.log" | ForEach-Object {
    Write-Host "  Removing $($_.FullName)" -ForegroundColor Gray
    Remove-Item $_.FullName -Force
    $removed += $_.FullName
}

# Remove temporary files
Write-Host "Removing temporary files..." -ForegroundColor Yellow
Get-ChildItem -Recurse -File | Where-Object { 
    $_.Name -like "*.tmp" -or 
    $_.Name -like "*.temp" -or 
    $_.Name -like "*.swp" -or
    $_.Name -like "*.swo" -or
    $_.Name -like "*~"
} | ForEach-Object {
    Write-Host "  Removing $($_.FullName)" -ForegroundColor Gray
    Remove-Item $_.FullName -Force
    $removed += $_.FullName
}

# Check for venv (should be ignored but warn if present)
if (Test-Path venv) {
    Write-Host ""
    Write-Host "⚠️  WARNING: venv/ directory exists" -ForegroundColor Yellow
    Write-Host "   This should be ignored by .gitignore" -ForegroundColor Yellow
    Write-Host "   If it's tracked, remove it with: git rm -r --cached venv" -ForegroundColor Yellow
    $skipped += "venv/ (should be ignored)"
}

# Summary
Write-Host ""
Write-Host "=" * 60 -ForegroundColor Cyan
Write-Host "Cleanup Summary" -ForegroundColor Cyan
Write-Host "=" * 60 -ForegroundColor Cyan

if ($removed.Count -gt 0) {
    Write-Host "✅ Removed $($removed.Count) file(s)/directory(ies):" -ForegroundColor Green
    $removed | ForEach-Object {
        Write-Host "   - $_" -ForegroundColor Gray
    }
} else {
    Write-Host "✅ No files to remove" -ForegroundColor Green
}

if ($skipped.Count -gt 0) {
    Write-Host ""
    Write-Host "⚠️  Skipped (check manually):" -ForegroundColor Yellow
    $skipped | ForEach-Object {
        Write-Host "   - $_" -ForegroundColor Gray
    }
}

Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "   1. Review .gitignore to ensure all patterns are covered" -ForegroundColor White
Write-Host "   2. If using git, check status: git status" -ForegroundColor White
Write-Host "   3. Verify .env is not tracked" -ForegroundColor White
Write-Host "   4. If .env is tracked, remove it from git" -ForegroundColor White
