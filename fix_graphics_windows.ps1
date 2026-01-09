# Windows Graphics Fix Script for MuJoCo
# This script diagnoses and fixes common graphics issues

Write-Host "======================================" -ForegroundColor Cyan
Write-Host "MuJoCo Graphics Fix for Windows" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

function Test-OpenGL {
    Write-Host "Testing OpenGL functionality..." -ForegroundColor Yellow

    try {
        python -c "
import sys
try:
    import mujoco
    print('MuJoCo imported successfully')

    # Try to load model
    m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
    d = mujoco.MjData(m)
    print('Model loaded successfully')

    # Try minimal viewer creation
    print('Testing viewer creation...')
    viewer = mujoco.viewer.launch_passive(m, d, show=False)
    viewer.close()
    print('Viewer test passed')

except Exception as e:
    print(f'Error: {e}')
    sys.exit(1)
"
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ OpenGL test passed" -ForegroundColor Green
            return $true
        } else {
            Write-Host "✗ OpenGL test failed" -ForegroundColor Red
            return $false
        }
    } catch {
        Write-Host "✗ OpenGL test failed with exception" -ForegroundColor Red
        return $false
    }
}

function Set-EnvironmentVariables {
    Write-Host "`nSetting environment variables for better compatibility..." -ForegroundColor Yellow

    # Create or update environment variables
    $envVars = @{
        'MUJOCO_GL' = 'glfw'
        'MUJOCO_VSYNC' = '0'
        'GLFW_VISIBLE' = '1'
        'GLFW_FOCUSED' = '1'
    }

    foreach ($var in $envVars.GetEnumerator()) {
        [Environment]::SetEnvironmentVariable($var.Key, $var.Value, 'User')
        Write-Host "Set $($var.Key) = $($var.Value)" -ForegroundColor Gray
    }

    Write-Host "✓ Environment variables set" -ForegroundColor Green
}

function Check-GraphicsDrivers {
    Write-Host "`nChecking graphics drivers..." -ForegroundColor Yellow

    try {
        $graphicsCards = Get-WmiObject Win32_VideoController
        foreach ($card in $graphicsCards) {
            Write-Host "Found: $($card.Name)" -ForegroundColor Gray
            Write-Host "  Driver: $($card.DriverVersion)" -ForegroundColor Gray
            Write-Host "  Status: $($card.Status)" -ForegroundColor Gray
        }
    } catch {
        Write-Host "Could not query graphics drivers" -ForegroundColor Yellow
    }
}

function Test-SoftwareRendering {
    Write-Host "`nTesting software rendering fallback..." -ForegroundColor Yellow

    try {
        # Temporarily set software rendering
        $env:MUJOCO_GL = 'software'

        python -c "
import sys
try:
    import mujoco
    m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
    d = mujoco.MjData(m)

    # Try viewer with software rendering
    viewer = mujoco.viewer.launch_passive(m, d, show=False)
    viewer.close()
    print('Software rendering test passed')

except Exception as e:
    print(f'Software rendering failed: {e}')
    sys.exit(1)
"

        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ Software rendering works" -ForegroundColor Green
            return $true
        } else {
            Write-Host "✗ Software rendering failed" -ForegroundColor Red
            return $false
        }
    } catch {
        Write-Host "✗ Software rendering test failed" -ForegroundColor Red
        return $false
    }
}

function Show-Recommendations {
    Write-Host ""
    Write-Host "======================================" -ForegroundColor Cyan
    Write-Host "RECOMMENDATIONS:" -ForegroundColor Cyan
    Write-Host "======================================" -ForegroundColor Cyan
    Write-Host ""

    Write-Host "1. Update Graphics Drivers:" -ForegroundColor Yellow
    Write-Host "   - Visit your GPU manufacturer's website" -ForegroundColor White
    Write-Host "   - Download latest drivers for your graphics card" -ForegroundColor White
    Write-Host ""

    Write-Host "2. Try Different Rendering Modes:" -ForegroundColor Yellow
    Write-Host "   Run in PowerShell:" -ForegroundColor White
    Write-Host "   `$env:MUJOCO_GL = 'software'" -ForegroundColor Gray
    Write-Host "   python summit_test_gui_fixed.py" -ForegroundColor Gray
    Write-Host ""
    Write-Host "   Or try EGL backend:" -ForegroundColor White
    Write-Host "   `$env:MUJOCO_GL = 'egl'" -ForegroundColor Gray
    Write-Host "   python summit_test_gui_fixed.py" -ForegroundColor Gray
    Write-Host ""

    Write-Host "3. Run as Administrator:" -ForegroundColor Yellow
    Write-Host "   - Right-click PowerShell -> Run as administrator" -ForegroundColor White
    Write-Host ""

    Write-Host "4. Disable Antivirus Temporarily:" -ForegroundColor Yellow
    Write-Host "   - Some antivirus software blocks OpenGL calls" -ForegroundColor White
    Write-Host ""

    Write-Host "5. Try Integrated Graphics:" -ForegroundColor Yellow
    Write-Host "   - If you have both integrated and dedicated GPU," -ForegroundColor White
    Write-Host "     try disabling the dedicated GPU temporarily" -ForegroundColor White
    Write-Host ""

    Write-Host "6. Alternative: Use the Pure Version" -ForegroundColor Green
    Write-Host "   python summit_test_pure.py --save-data" -ForegroundColor White
    Write-Host "   (This works without any graphics requirements)" -ForegroundColor Gray
}

# Main execution
Check-GraphicsDrivers
Set-EnvironmentVariables

$openglWorks = Test-OpenGL
$softwareWorks = Test-SoftwareRendering

Write-Host "`n======================================" -ForegroundColor Cyan
Write-Host "DIAGNOSTIC RESULTS:" -ForegroundColor Cyan
Write-Host "======================================" -ForegroundColor Cyan

if ($openglWorks) {
    Write-Host "✅ Hardware OpenGL: Working" -ForegroundColor Green
    Write-Host "`nYou can run: python summit_test_gui_fixed.py" -ForegroundColor Green
} elseif ($softwareWorks) {
    Write-Host "⚠️ Hardware OpenGL: Failed" -ForegroundColor Yellow
    Write-Host "✅ Software OpenGL: Working" -ForegroundColor Green
    Write-Host "`nRun with software rendering:" -ForegroundColor Cyan
    Write-Host "`$env:MUJOCO_GL = 'software'; python summit_test_gui_fixed.py" -ForegroundColor White
} else {
    Write-Host "❌ All OpenGL modes failed" -ForegroundColor Red
    Write-Host "🔄 Use the pure version instead:" -ForegroundColor Yellow
    Write-Host "python summit_test_pure.py" -ForegroundColor Green
}

Show-Recommendations

Write-Host "`nPress any key to exit..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey('NoEcho,IncludeKeyDown')
