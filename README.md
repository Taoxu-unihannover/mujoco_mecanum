# Mecanum Drive in Mujoco
![mecanum_video](images/mecanum_motion.gif)


This code implements the collision model of Mecanum wheels to mimic the actual driving behavior of wheels.

By using macro file, users can develop their robot model easily.

- Mecamum wheel model (visual and collision) for Mujoco.
- Python3 based [macro](wheel_code_gen.py)
- Example code about SUMMIT-XL STEEL


### Model Image
| Collision Model                            | Visual Model                                 |  
| ------------------------------------------ | -------------------------------------------- | 
| ![mecanum_model](images/mecanum_model.png) | ![mecanum_visual](images/mecanum_visual.png) | 




# Requirement
- [mujoco_py](https://github.com/openai/mujoco-py)
- numpy (`pip install numpy`)
- argparse (`pip install argparse`)

# Usage
In [macro](wheel_code_gen.py) code, there are some parameters that can be customized according to user settings.
  1. link_name: link name of wheel
  2. n_roller: number of rollers of wheel
  3. pos: position of wheel wrt body frame
  4. mass: mass of a wheel
  5. diag_inertia: diagonal inertia of a wheel [ixx, iyy, izz]
  6. size: size of a wheel [radius, height]
  7. type: type of a wheel (1 or 2)

```bash
python3 wheel_code_gen.py --link_name mecanum 
```

After running this code, you can get `wheel.xml`. Using this, you can implement collision model of mecanum wheel.


# Example
SUMMIT XL STEEL model was used to implement mecanum wheel.

In this [code](robots/summit_xl_description/assets/summit_xls.urdf.xml), you can see how to use.

And you can simmulate this model.
```
python3 summit_test.py
```

## Troubleshooting

### Graphics/OpenGL Issues in WSL
If you encounter OpenGL/GLFW errors when running the simulation, try these solutions:

1. **Install graphics drivers** (run in WSL terminal):
   ```bash
   sudo apt update
   sudo apt install -y libgl1-mesa-glx libgl1-mesa-dri libegl1-mesa libgles2-mesa mesa-utils libglu1-mesa
   ```

   Or run the provided script:
   ```bash
   bash fix_graphics.sh
   ```

   Or from Windows Command Prompt/PowerShell:
   ```cmd
   install_drivers_wsl.bat
   ```

2. **Run in headless mode** (no GUI, for servers or WSL):
   ```bash
   python3 summit_test.py --headless
   ```

   The headless mode will run the simulation for 20,000 steps without any GUI and then exit automatically. This is perfect for WSL environments or automated testing.

3. **Additional troubleshooting**:
   - If graphics drivers still don't work, you may need to enable WSL2 GPU acceleration in Windows
   - Try updating your Windows graphics drivers
   - Use the offscreen rendering version: `python3 summit_test_offscreen.py`
   - As a last resort, use headless mode which works reliably in WSL

4. **Alternative: Offscreen Rendering**
   ```bash
   python3 summit_test_offscreen.py --record  # Record to video
   python3 summit_test_offscreen.py --steps 10000  # Custom step count
   ```

   This uses MuJoCo's built-in offscreen renderer and works reliably in WSL.

5. **Pure Headless Mode (Recommended for WSL)**
   ```bash
   python3 summit_test_pure.py --steps 10000  # Run 10k steps
   python3 summit_test_pure.py --save-data  # Save data to CSV
   ```

   This version has ZERO graphics dependencies and is guaranteed to work in WSL.

5. **Run the diagnostic script**:
   ```bash
   python3 setup_wsl_graphics.py
   ```

   This will check your WSL graphics setup and provide specific recommendations.

## Windows GUI Mode (For Visual Output)

If you want to see the graphical simulation, run it on Windows instead of WSL:

### Quick Setup (PowerShell as Administrator):
```powershell
# Run the setup script
.\setup_windows.ps1
```

### Manual Setup:
1. Install Python 3.8+ on Windows
2. Install dependencies:
   ```cmd
   pip install -r requirements_windows.txt
   ```

### Run GUI Simulation:
```cmd
# Option 1: Direct Python
python summit_test_gui_fixed.py

# Option 2: Use batch file
run_gui_windows.bat

# Option 3: Run graphics diagnostic
.\fix_graphics_windows.ps1
```

### If GUI Still Has Issues:
```cmd
# Quick fix (tries different rendering modes automatically)
quick_fix.bat

# Test which rendering modes work on your system
python test_rendering.py

# Try software rendering manually
set MUJOCO_GL=software && python summit_test_gui_fixed.py

# Try EGL backend
set MUJOCO_GL=egl && python summit_test_gui_fixed.py

# Or use the pure version (no graphics needed)
python summit_test_pure.py --save-data
```

The GUI will show the Summit robot moving through different phases:
- **Stop**: Robot stationary
- **Forward**: Moving straight ahead
- **Turn Right**: Rotating clockwise
- **Backward**: Moving in reverse
- **Turn Left**: Rotating counter-clockwise


# Notice
For using this model, you can not use velocity actuator like below.
```
<actuator>
  <velocity name="mecanum_wheel_joint" .../>
</actuator>
```
Rather than using velocity, use force based actuator.
```
<actuator>
  <motor name="mecanum_wheel_joint" .../>
</actuator>
```
And in controller code, you can control wheel by PID controller like this [code](summit_test.py).

# License
`mujoco mecanum` is releasd under MIT license. Please see the [LICENSE](LICENSE) file for more information.
