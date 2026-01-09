@echo off
echo ===========================================
echo MuJoCo Graphics Quick Fix
echo ===========================================
echo.
echo This script tries different rendering modes
echo to fix display issues with MuJoCo GUI.
echo.

echo Testing software rendering mode...
echo.

set MUJOCO_GL=software
python summit_test_gui_fixed.py

if %ERRORLEVEL% EQU 0 (
    echo.
    echo SUCCESS: Software rendering worked!
    echo You can now run: python summit_test_gui_fixed.py
    echo (with MUJOCO_GL=software set)
) else (
    echo.
    echo Software rendering failed, trying EGL...
    echo.

    set MUJOCO_GL=egl
    python summit_test_gui_fixed.py

    if %ERRORLEVEL% EQU 0 (
        echo.
        echo SUCCESS: EGL rendering worked!
        echo You can now run: python summit_test_gui_fixed.py
        echo (with MUJOCO_GL=egl set)
    ) else (
        echo.
        echo Both rendering modes failed.
        echo.
        echo RECOMMENDATIONS:
        echo 1. Update your graphics drivers
        echo 2. Try running as Administrator
        echo 3. Disable antivirus temporarily
        echo 4. Use the pure version instead:
        echo    python summit_test_pure.py --save-data
    )
)

echo.
pause

