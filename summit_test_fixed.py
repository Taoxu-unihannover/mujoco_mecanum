#!/usr/bin/env python3
"""
Fixed MuJoCo Summit Test for WSL
Avoids EGL initialization issues by using GLFW backend
"""

# Set graphics backend BEFORE importing mujoco
import os
os.environ['MUJOCO_GL'] = 'glfw'

import time
import mujoco
import mujoco.viewer
import numpy as np
import argparse

def main():
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='Fixed MuJoCo Summit Test for WSL')
    parser.add_argument('--headless', action='store_true', help='Run in headless mode without GUI')
    parser.add_argument('--steps', type=int, default=20000, help='Number of simulation steps')
    args = parser.parse_args()

    print("Fixed MuJoCo Summit Test")
    print("========================")
    print(f"Graphics backend: {os.environ.get('MUJOCO_GL', 'default')}")

    # Load model
    try:
        m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        d = mujoco.MjData(m)
        print("[OK] Model loaded successfully")
        print(f"  DOF: {m.nq}, Actuators: {m.nu}")
    except Exception as e:
        print(f"[FAIL] Failed to load model: {e}")
        return

    # Simulation parameters
    mobile_kv = 200.0
    mobile_dot = np.zeros(4)
    target_vel_list = np.array([
        [1, 1, 1, 1],        # Forward
        [1.5, -1.5, -1.5, 1.5],  # Turn/rotate
        [-1, -1, -1, -1],     # Backward
        [-1.5, 1.5, 1.5, -1.5]   # Turn other way
    ])

    command = np.zeros(4)
    t = 0
    delay = 1000

    if args.headless:
        # Headless mode - run simulation without GUI
        print(f"Running in headless mode for {args.steps} steps...")

        start_time = time.time()
        for step in range(args.steps):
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
                phase = "Delay/Stop"
            elif t < delay + 4000:
                target_vel = target_vel_list[0, :]
                phase = "Forward"
            elif t < delay + 8000:
                target_vel = target_vel_list[1, :]
                phase = "Turn Right"
            elif t < delay + 12000:
                target_vel = target_vel_list[2, :]
                phase = "Backward"
            elif t < delay + 16000:
                target_vel = target_vel_list[3, :]
                phase = "Turn Left"
            else:
                target_vel = np.zeros(4)
                phase = "Stop"

            # PID control
            command = (target_vel - mobile_dot) * mobile_kv

            # Apply control (note wheel order mapping)
            d.ctrl[0] = command[1]  # Front right
            d.ctrl[1] = command[0]  # Front left
            d.ctrl[2] = command[3]  # Back right
            d.ctrl[3] = command[2]  # Back left

            # Logging
            if t % 100 == 0:
                elapsed = time.time() - start_time
                progress = (t + 1) / args.steps * 100
                print("2.1f"
                      f"Phase: {phase} | "
                      ".2f"
                      ".3f"
                      f"Vel: [{mobile_dot[0]:.2f}, {mobile_dot[1]:.2f}, {mobile_dot[2]:.2f}, {mobile_dot[3]:.2f}]")

            # Maintain real-time pacing
            time_until_next_step = m.opt.timestep - (time.time() - step_start)
            if time_until_next_step > 0 and time_until_next_step < 0.1:
                time.sleep(time_until_next_step)

            t += 1

        total_time = time.time() - start_time
        print("\n=== Headless Simulation Complete ===")
        print(".2f")
        print(".1f")
        print(f"Final position: [{d.qpos[0]:.3f}, {d.qpos[1]:.3f}, {d.qpos[2]:.3f}]")

    else:
        # GUI mode
        print("Launching GUI visualization...")
        print("If you see graphics issues, use --headless mode")
        print("Using minimal UI settings for better compatibility")

        try:
            with mujoco.viewer.launch_passive(
                m,
                d,
                show_left_ui=False,   # Disable left UI panel to reduce rendering load
                show_right_ui=False   # Disable right UI panel for stability
            ) as viewer:
                start = time.time()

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
                    elif t < delay + 4000:
                        target_vel = target_vel_list[0, :]
                    elif t < delay + 8000:
                        target_vel = target_vel_list[1, :]
                    elif t < delay + 12000:
                        target_vel = target_vel_list[2, :]
                    elif t < delay + 16000:
                        target_vel = target_vel_list[3, :]
                    else:
                        target_vel = np.zeros(4)

                    # PID control
                    command = (target_vel - mobile_dot) * mobile_kv

                    # Apply control
                    d.ctrl[0] = command[1]  # Front right
                    d.ctrl[1] = command[0]  # Front left
                    d.ctrl[2] = command[3]  # Back right
                    d.ctrl[3] = command[2]  # Back left

                    viewer.sync()

                    # Logging
                    if t % 100 == 0:
                        elapsed = time.time() - start
                        pos = d.qpos[:3]
                        print("2.1f"
                              f"Phase: {t//4000%5} | "
                              ".3f")

                    # Maintain real-time pacing
                    time_until_next_step = m.opt.timestep - (time.time() - step_start)
                    if time_until_next_step > 0 and time_until_next_step < 0.1:
                        time.sleep(time_until_next_step)

                    t += 1

        except Exception as e:
            print(f"GUI mode failed: {e}")
            print("Falling back to headless mode...")
            print("Run with --headless flag for reliable operation")

if __name__ == "__main__":
    main()
