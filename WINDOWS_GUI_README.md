# MuJoCo Summit Simulation - Windows GUI Mode

This guide helps you run the graphical version of the MuJoCo simulation on Windows.

## Why Windows GUI?

WSL (Windows Subsystem for Linux) has limitations with OpenGL graphics. For the best visual experience, run the GUI version directly on Windows.

## Quick Start

### 1. Install Python (if not already installed)
- Download from: https://python.org/downloads/
- **Important**: Check "Add Python to PATH" during installation
- Choose Python 3.8 or newer

### 2. Open PowerShell as Administrator
- Press `Win + X` and select "Windows PowerShell (Administrator)"
- Or search for "PowerShell", right-click, and "Run as administrator"

### 3. Navigate to the project folder
```powershell
cd "D:\028-SportsMate\Repo-base\sim-to-real-main\sim-to-real-main\mujoco_mecanum"
```

### 4. Run the setup script
```powershell
.\setup_windows.ps1
```
This will automatically install all required packages.

## Manual Installation (Alternative)

If the PowerShell script doesn't work:

1. Open Command Prompt or PowerShell
2. Install packages manually:
   ```cmd
   pip install mujoco numpy glfw
   ```

## Running the Simulation

### Method 1: Batch File (Easiest)
```cmd
run_gui_windows.bat
```

### Method 2: Direct Python
```cmd
python summit_test_gui_fixed.py
```

### Method 3: Run Graphics Diagnostic
```powershell
.\fix_graphics_windows.ps1
```

### Method 4: Software Rendering (if hardware fails)
```powershell
$env:MUJOCO_GL = 'software'
python summit_test_gui_fixed.py
```

### Method 5: Quick Fix (Recommended)
```cmd
quick_fix.bat
```

### Method 6: Test Rendering Modes
```cmd
python test_rendering.py
```

## What You'll See

The simulation shows a Summit XL robot with mecanum wheels performing different movements:

1. **Stop Phase**: Robot remains stationary (first 1000 steps)
2. **Forward**: All wheels move forward in sync
3. **Turn Right**: Front-left and back-right wheels move forward, others backward
4. **Backward**: All wheels move backward
5. **Turn Left**: Opposite of turn right
6. **Final Stop**: Robot stops moving

The GUI window shows:
- 3D model of the robot
- Real-time physics simulation
- Smooth animations at 60 FPS
- Console output with velocity and position data

## Controls

- **Close the window** to stop the simulation
- **Watch the console** for detailed status information

## Troubleshooting

### "Python not found"
- Reinstall Python and make sure "Add to PATH" is checked
- Or use full path: `C:\Python38\python.exe summit_test_gui.py`

### Import errors
- Try: `pip install --upgrade mujoco numpy glfw`
- Or: `python -m pip install mujoco numpy glfw`

### Graphics driver issues
- Update your graphics drivers from the manufacturer's website
- Make sure you have a dedicated graphics card (NVIDIA/AMD)

### Screen flickering or display corruption
- Run the diagnostic script: `.\fix_graphics_windows.ps1`
- Update graphics drivers to latest version
- Try software rendering: `$env:MUJOCO_GL = 'software'`
- Disable V-sync in graphics control panel
- Try running in compatibility mode

### "gladLoadGL error" or OpenGL errors
- Run diagnostic script first: `.\fix_graphics_windows.ps1`
- Update graphics drivers
- Try disabling antivirus temporarily
- Try integrated graphics instead of dedicated GPU

### Window opens but shows nothing
- Check OpenGL 3.3+ support
- Try different backend: `$env:MUJOCO_GL = 'egl'`
- Run as administrator

### Performance issues
- Close other applications
- The simulation runs in real-time, so expect ~60 FPS

## Comparison: WSL vs Windows

| Feature | WSL (Headless) | Windows (GUI) |
|---------|----------------|----------------|
| Graphics | ❌ No GUI | ✅ Full 3D visualization |
| Performance | ⚡ Fast (no rendering) | 🐌 Slower (with rendering) |
| Setup | Easy | Requires Windows Python |
| Data Export | ✅ CSV output | ✅ CSV output |
| Real-time | ✅ Yes | ✅ Yes |

## Need Help?

If you encounter issues:
1. Check the console output for error messages
2. Verify Python and packages are installed correctly
3. Try running the setup script again
4. Check Windows graphics drivers are up to date
