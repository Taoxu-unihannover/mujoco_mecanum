#!/usr/bin/env python3
"""
MuJoCo Summit Test with GUI - Windows Compatible Version
Run this on Windows (not WSL) to see graphical output
"""

import time
import mujoco
import mujoco.viewer
import numpy as np

print("Starting MuJoCo Summit Simulation with GUI...")
print("Make sure you're running this on Windows (not WSL)")
print()

# Load model
m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
d = mujoco.MjData(m)

print(f"Model loaded: {m.nq} DoF, {m.nu} actuators")

# Simulation parameters
mobile_kv = 200.0
mobile_dot = np.zeros(4)
target_vel_list = np.array([[1,1,1,1],
                           [1.5,-1.5,-1.5,1.5],
                           [-1,-1,-1,-1],
                           [-1.5,1.5,1.5,-1.5]])
command = np.zeros(4)
t = 0
delay = 1000

print("Opening GUI window...")
print("Controls:")
print("- Close window to exit")
print("- Watch the robot move through different phases")
print()

try:
    with mujoco.viewer.launch_passive(m, d) as viewer:
        start = time.time()

        # Contact display (optional)
        # viewer.opt.flags[mujoco.mjtVisFlag.mjVIS_CONTACTPOINT] = 1

        while viewer.is_running():
            step_start = time.time()

            # Step physics
            mujoco.mj_step(m, d)

            # Get current wheel velocities
            mobile_dot[0] = d.qvel[19]  # R1_front_left_wheel_rolling_joint
            mobile_dot[1] = d.qvel[6]   # R1_front_right_wheel_rolling_joint
            mobile_dot[2] = d.qvel[45]  # R1_back_left_wheel_rolling_joint
            mobile_dot[3] = d.qvel[32]  # R1_back_right_wheel_rolling_joint

            # Determine target velocity based on phase
            if t < delay:
                target_vel = np.zeros(4)
                phase = "Stop"
            elif t < delay+4000:
                target_vel = target_vel_list[0,:]
                phase = "Forward"
            elif t < delay+8000:
                target_vel = target_vel_list[1,:]
                phase = "Turn Right"
            elif t < delay+12000:
                target_vel = target_vel_list[2,:]
                phase = "Backward"
            elif t < delay+16000:
                target_vel = target_vel_list[3,:]
                phase = "Turn Left"
            else:
                target_vel = np.zeros(4)
                phase = "Stop"

            # PID control
            command = (target_vel - mobile_dot) * mobile_kv

            # Apply control
            d.ctrl[0] = command[1]  # Front right
            d.ctrl[1] = command[0]  # Front left
            d.ctrl[2] = command[3]  # Back right
            d.ctrl[3] = command[2]  # Back left

            # Update viewer
            viewer.sync()

            # Maintain real-time pacing
            time_until_next_step = m.opt.timestep - (time.time() - step_start)
            if time_until_next_step > 0:
                time.sleep(time_until_next_step)

            # Status update every 100 steps
            if t % 100 == 0:
                elapsed = time.time() - start
                print(f"Step {t} | Phase: {phase} | "
                      f"Target: [{target_vel[0]:.1f}, {target_vel[1]:.1f}, {target_vel[2]:.1f}, {target_vel[3]:.1f}] | "
                      f"Actual: [{mobile_dot[0]:.1f}, {mobile_dot[1]:.1f}, {mobile_dot[2]:.1f}, {mobile_dot[3]:.1f}] | "
                      f"Pos: [{d.qpos[0]:.3f}, {d.qpos[1]:.3f}]")

            t += 1

except KeyboardInterrupt:
    print("\nSimulation interrupted by user")
except Exception as e:
    print(f"\nError during simulation: {e}")
    import traceback
    traceback.print_exc()

print("\nSimulation ended.")
total_time = time.time() - start if 'start' in locals() else 0
if total_time > 0:
    print(".2f")
    print(f"Final position: [{d.qpos[0]:.3f}, {d.qpos[1]:.3f}, {d.qpos[2]:.3f}]")

