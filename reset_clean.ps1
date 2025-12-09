# Complete Python Cache and Kernel Reset Script
# This script aggressively clears all Python caches and temporary files

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Python Complete Reset" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Kill all Python processes
Write-Host "[1/7] Terminating Python processes..." -ForegroundColor Yellow
$pythonProcesses = Get-Process python -ErrorAction SilentlyContinue
if ($pythonProcesses) {
    $pythonProcesses | Stop-Process -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 2
    Write-Host "Python processes terminated" -ForegroundColor Green
} else {
    Write-Host "No Python processes running" -ForegroundColor Green
}
Write-Host ""

# Step 2: Clear __pycache__ directories
Write-Host "[2/7] Clearing cache directories..." -ForegroundColor Yellow
$cacheCount = 0
Get-ChildItem -Path "c:\Users\Matthias\OneDrive - Brainzina GmbH\Python" -Recurse -Directory -Filter "__pycache__" -ErrorAction SilentlyContinue | ForEach-Object {
    Remove-Item -Path $_.FullName -Recurse -Force -ErrorAction SilentlyContinue
    $cacheCount++
}
Write-Host "Removed $cacheCount pycache directories" -ForegroundColor Green
Write-Host ""

# Step 3: Clear compiled Python files
Write-Host "[3/7] Clearing compiled files..." -ForegroundColor Yellow
$compiledCount = 0
Get-ChildItem -Path "c:\Users\Matthias\OneDrive - Brainzina GmbH\Python" -Recurse -File -Include "*.pyc", "*.pyo" -ErrorAction SilentlyContinue | ForEach-Object {
    Remove-Item -Path $_.FullName -Force -ErrorAction SilentlyContinue
    $compiledCount++
}
Write-Host "Removed $compiledCount compiled files" -ForegroundColor Green
Write-Host ""

# Step 4: Clear Python temporary files
Write-Host "[4/7] Clearing temporary files..." -ForegroundColor Yellow
$tempPatterns = @(
    "$env:TEMP\python*",
    "$env:LOCALAPPDATA\Python\Cache"
)
foreach ($pattern in $tempPatterns) {
    Get-Item -Path $pattern -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
}
Write-Host "Temporary files cleared" -ForegroundColor Green
Write-Host ""

# Step 5: Clear pip cache
Write-Host "[5/7] Clearing pip cache..." -ForegroundColor Yellow
try {
    & pip cache purge 2>$null
    Write-Host "Pip cache purged" -ForegroundColor Green
} catch {
    Write-Host "Pip cache cleared or not available" -ForegroundColor Green
}
Write-Host ""

# Step 6: Verify Python
Write-Host "[6/7] Verifying Python..." -ForegroundColor Yellow
$pythonVer = & python --version 2>&1
Write-Host "Python version: $pythonVer" -ForegroundColor Green
Write-Host ""

# Step 7: Ready to run
Write-Host "[7/7] Environment ready" -ForegroundColor Yellow
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Reset Complete" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Start-Sleep -Seconds 1

# Run Main.py
Write-Host "Starting simulation..." -ForegroundColor Cyan
Write-Host ""

Set-Location "c:\Users\Matthias\OneDrive - Brainzina GmbH\Python\CadPedSimulator"
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:PYTHONUNBUFFERED = "1"

python Main.py

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Simulation Complete" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
