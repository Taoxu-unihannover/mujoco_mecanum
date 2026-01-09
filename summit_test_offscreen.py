#!/usr/bin/env python3
"""
MuJoCo Summit Test with Offscreen Rendering
This version uses offscreen rendering instead of GLFW window
"""

import time
import mujoco
import numpy as np
import argparse

# Parse command line arguments
parser = argparse.ArgumentParser()
parser.add_argument('--record', action='store_true', help='Record simulation to video')
parser.add_argument('--steps', type=int, default=20000, help='Number of simulation steps')
args = parser.parse_args()

# Load model
m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
d = mujoco.MjData(m)

# Try to create offscreen renderer - this may fail in WSL
render = None
try:
    # Try different rendering approaches
    if hasattr(mujoco, 'renderer'):
        try:
            # MuJoCo 3.0+ approach
            render = mujoco.renderer.Renderer(m, height=480, width=640)
            print("✓ Using MuJoCo 3.0+ offscreen renderer")
        except Exception as e:
            print(f"✗ Modern renderer failed: {e}")

    # Fallback: try software rendering
    if render is None:
        try:
            # Set headless mode for GLFW
            os.environ['MUJOCO_GL'] = 'egl'
            render = mujoco.renderer.Renderer(m, height=480, width=640)
            print("✓ Using EGL offscreen renderer")
        except Exception as e:
            print(f"✗ EGL renderer failed: {e}")

except ImportError:
    print("✗ mujoco.renderer not available")

if render is None:
    print("⚠ Running in pure headless mode (no rendering)")
    print("Simulation will run but no video recording possible")

mobile_kv = 200.0
mobile_dot = np.zeros(4)
target_vel_list = np.array([[1,1,1,1],
                           [1.5,-1.5,-1.5,1.5],
                           [-1,-1,-1,-1],
                           [-1.5,1.5,1.5,-1.5]])
command = np.zeros(4)
t = 0
delay = 1000

print("Starting MuJoCo simulation with offscreen rendering...")
print(f"Will run for {args.steps} steps")

# Simulation loop
start = time.time()
frames = [] if args.record else None

for t in range(args.steps):
    step_start = time.time()
    mujoco.mj_step(m, d)

    # Get current wheel velocity
    mobile_dot[0] = d.qvel[19] # R1_front_left_wheel_rolling_joint
    mobile_dot[1] = d.qvel[6]  # R1_front_right_wheel_rolling_joint
    mobile_dot[2] = d.qvel[45] # R1_back_left_wheel_rolling_joint
    mobile_dot[3] = d.qvel[32] # R1_back_right_wheel_rolling_joint

    if t < delay:
        target_vel = np.zeros(4)
    elif t < delay+4000:
        target_vel = target_vel_list[0,:]
    elif t < delay+8000:
        target_vel = target_vel_list[1,:]
    elif t < delay+12000:
        target_vel = target_vel_list[2,:]
    elif t < delay+16000:
        target_vel = target_vel_list[3,:]
    else:
        target_vel = np.zeros(4)

    command = (target_vel - mobile_dot) * mobile_kv

    d.ctrl[0] = command[1]
    d.ctrl[1] = command[0]
    d.ctrl[2] = command[3]
    d.ctrl[3] = command[2]

    # Render frame if recording
    if args.record and render is not None:
        try:
            render.update_scene(d)
            img = render.render()
            frames.append(img)
        except Exception as e:
            print(f"Rendering error: {e}")
            args.record = False

    # Rudimentary time keeping
    time_until_next_step = m.opt.timestep - (time.time() - step_start)
    if time_until_next_step > 0:
        time.sleep(time_until_next_step)

    if t % 100 == 0:
        print(f"Step {t}:")
        print(f"  Current velocity: {mobile_dot}")
        print(f"  Control force: {command}")
        print()

total_time = time.time() - start
print(".2f")
print(f"Simulation speed: {args.steps / total_time:.1f} steps/second")

# Save video if recorded
if args.record and frames and render is not None:
    try:
        import imageio
        print("Saving video...")
        imageio.mimsave('summit_simulation.mp4', frames, fps=30)
        print("✓ Video saved as 'summit_simulation.mp4'")
    except ImportError:
        print("✗ imageio not available for video saving")
        print("Install with: pip install imageio")
    except Exception as e:
        print(f"✗ Video saving failed: {e}")

print("Simulation completed successfully!")
