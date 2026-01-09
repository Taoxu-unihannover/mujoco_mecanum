# MuJoCo Mecanum Wheel Visualization

This directory contains scripts for visualizing Mecanum wheel robot simulation in MuJoCo.

## Quick Start

### 1. Basic Visualization Test
```bash
python minimal_visualization.py
```
- Tests basic graphics functionality
- Shows robot with simple oscillating movement
- Confirms your graphics setup is working

### 2. Advanced Visualization Demo
```bash
python mecanum_visualization.py
```
- Demonstrates all Mecanum wheel movement patterns
- Cycles through: Forward, Backward, Strafe, Rotation, Diagonal
- Real-time 3D visualization
- Shows position updates in terminal

## Movement Patterns Demonstrated

| Pattern | Wheel Velocities | Description |
|---------|------------------|-------------|
| Stop | [0, 0, 0, 0] | All wheels stop |
| Forward | [1, 1, 1, 1] | All wheels same direction |
| Backward | [-1, -1, -1, -1] | All wheels opposite direction |
| Strafe Left | [-1, 1, 1, -1] | Front-left & rear-right backward, others forward |
| Strafe Right | [1, -1, -1, 1] | Front-left & rear-right forward, others backward |
| Rotate Left | [1, -1, 1, -1] | Left side forward, right side backward |
| Rotate Right | [-1, 1, -1, 1] | Left side backward, right side forward |
| Diagonal | [1, 0, 0, 1] | Front-left & rear-right forward |

## Troubleshooting

### Graphics Issues
If you encounter graphics problems:

1. **Check graphics backend**:
   ```bash
   python test_graphics_fix.py
   ```

2. **Test basic functionality**:
   ```bash
   python test_physics_ascii.py
   ```

3. **Environment variables** (if needed):
   ```bash
   export MUJOCO_GL=glfw
   python mecanum_visualization.py
   ```

### WSL-Specific Issues
For WSL users, ensure:
- VcXsrv is running on Windows
- DISPLAY variable is set: `export DISPLAY=:0`
- Graphics drivers are installed in WSL

## Understanding the Output

When running visualization, you'll see:
- **Terminal output**: Position coordinates and current movement pattern
- **3D window**: Real-time robot animation (if graphics work)
- **Pattern cycling**: Automatic switching between movement modes

## Extending the Visualization

### Adding New Patterns
Edit `mecanum_visualization.py` and add to the `patterns` dictionary:
```python
'new_pattern': {'name': 'New Pattern', 'vel': [vx, vy, ω], 'duration': steps}
```

### Custom Control
Modify the `update_control()` method to implement:
- PID controllers
- Trajectory following
- Sensor-based navigation

### Data Recording
Add data logging to save position/velocity data for analysis.

## Performance Notes

- **Frame rate**: Limited to ~100 FPS for smooth visualization
- **Simulation speed**: Real-time with 0.01s frame timing
- **Control scaling**: Velocities scaled by 0.5 for stability

## Next Steps

After confirming visualization works:
1. **Develop control algorithms** using the physics simulation
2. **Add sensors** (LiDAR, camera) to the model
3. **Implement navigation** and obstacle avoidance
4. **Create reinforcement learning** environments

The visualization confirms your MuJoCo setup is working correctly for robot simulation development!
