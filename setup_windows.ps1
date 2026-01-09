# Windows Setup Script for MuJoCo GUI
# Run this in PowerShell as Administrator

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "MuJoCo GUI Setup for Windows" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
    } else {
        throw "Python not found"
    }
} catch {
    Write-Host "✗ Python not found. Please install Python 3.8+ from https://python.org" -ForegroundColor Red
    Write-Host "Make sure to check 'Add Python to PATH' during installation" -ForegroundColor Yellow
    exit 1
}

# Install required packages
Write-Host "`nInstalling required packages..." -ForegroundColor Yellow
Write-Host "This may take a few minutes..." -ForegroundColor Yellow

$packages = @("mujoco", "numpy", "glfw")
foreach ($package in $packages) {
    Write-Host "Installing $package..." -ForegroundColor Gray
    pip install $package
    if ($LASTEXITCODE -ne 0) {
        Write-Host "✗ Failed to install $package" -ForegroundColor Red
    } else {
        Write-Host "✓ $package installed" -ForegroundColor Green
    }
}

# Test installation
Write-Host "`nTesting MuJoCo installation..." -ForegroundColor Yellow
python -c "
import mujoco
import numpy as np
print('✓ MuJoCo version:', mujoco.__version__)
print('✓ NumPy version:', np.__version__)
print('✓ Basic imports successful')
"

if ($LASTEXITCODE -eq 0) {
    Write-Host "`n🎉 Setup completed successfully!" -ForegroundColor Green
    Write-Host "`nTo run the GUI simulation:" -ForegroundColor Cyan
    Write-Host "1. Open Command Prompt or PowerShell" -ForegroundColor White
    Write-Host "2. Navigate to this folder" -ForegroundColor White
    Write-Host "3. Run: python summit_test_gui.py" -ForegroundColor White
    Write-Host "4. Or use the batch file: run_gui_windows.bat" -ForegroundColor White
} else {
    Write-Host "`n❌ Setup failed. Please check the error messages above." -ForegroundColor Red
}

Write-Host "`nPress any key to exit..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')

