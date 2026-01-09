@echo off
echo Installing Mesa graphics drivers for MuJoCo in WSL...
echo.
wsl sudo apt update
wsl sudo apt install -y libgl1-mesa-glx libgl1-mesa-dri libegl1-mesa libgles2-mesa mesa-utils libglu1-mesa libglu1-mesa-dev
echo.
echo Graphics drivers installed. You can now try running:
echo python3 summit_test.py
echo.
pause

