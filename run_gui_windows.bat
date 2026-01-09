@echo off
echo ===========================================
echo MuJoCo Summit Simulation - GUI Mode
echo ===========================================
echo.
echo This will run the simulation with graphical interface
echo Make sure you have Python and MuJoCo installed on Windows
echo.
echo Requirements:
echo - Python 3.8+
echo - mujoco (pip install mujoco)
echo - numpy (pip install numpy)
echo - glfw (usually comes with mujoco)
echo.

set /p choice="Do you want to run the GUI simulation now? (y/n): "
if /i "%choice%"=="y" goto run_sim
if /i "%choice%"=="yes" goto run_sim
goto end

:run_sim
echo.
echo Starting MuJoCo Summit simulation with GUI...
echo (Close the window to stop the simulation)
echo.

python summit_test_gui.py

goto end

:end
echo.
echo Press any key to exit...
pause >nul

