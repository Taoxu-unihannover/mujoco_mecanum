#!/usr/bin/env python3
"""
MuJoCo Summit Test with GUI - Fixed Version for Windows
Improved version with better OpenGL handling and debugging options
"""

import time
import mujoco
import mujoco.viewer
import numpy as np
import os

def setup_opengl_environment():
    """Set up OpenGL environment variables for better compatibility"""
    # Force software rendering if hardware fails
    # os.environ['MUJOCO_GL'] = 'egl'  # Try EGL first
    # If EGL fails, MuJoCo will fall back to GLFW

    # Disable vsync to prevent flickering
    os.environ['MUJOCO_VSYNC'] = '0'

    # Set GLFW hints for better compatibility
    os.environ['GLFW_VISIBLE'] = '1'  # Make window visible
    os.environ['GLFW_FOCUSED'] = '1'  # Window gets focus

def create_viewer_with_fallbacks(m, d):
    """Try different viewer creation methods"""
    print("Attempting to create GUI viewer...")

    # Method 1: Standard launch_passive
    try:
        print("Trying standard viewer...")
        viewer = mujoco.viewer.launch_passive(m, d)
        print("✓ Standard viewer created successfully")
        return viewer
    except Exception as e:
        print(f"✗ Standard viewer failed: {e}")

    # Method 2: Try with explicit GLFW backend
    try:
        print("Trying GLFW backend...")
        os.environ['MUJOCO_GL'] = 'glfw'
        viewer = mujoco.viewer.launch_passive(m, d)
        print("✓ GLFW viewer created successfully")
        return viewer
    except Exception as e:
        print(f"✗ GLFW viewer failed: {e}")

    # Method 3: Try software rendering
    try:
        print("Trying software rendering...")
        os.environ['MUJOCO_GL'] = 'software'
        viewer = mujoco.viewer.launch_passive(m, d)
        print("✓ Software viewer created successfully")
        return viewer
    except Exception as e:
        print(f"✗ Software viewer failed: {e}")

    raise RuntimeError("All viewer creation methods failed. Check your graphics drivers.")

def main():
    print("Starting MuJoCo Summit Simulation with GUI (Fixed Version)...")
    print("This version includes improved OpenGL handling")
    print()

    # Set up environment
    setup_opengl_environment()

    try:
        # Load model
        print("Loading MuJoCo model...")
        m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        d = mujoco.MjData(m)
        print(f"✓ Model loaded: {m.nq} DoF, {m.nu} actuators")
        print()

        # Simulation parameters
        mobile_kv = 200.0
        mobile_dot = np.zeros(4)
        target_vel_list = np.array([
            [1, 1, 1, 1],        # Forward
            [1.5, -1.5, -1.5, 1.5],  # Turn right
            [-1, -1, -1, -1],     # Backward
            [-1.5, 1.5, 1.5, -1.5]   # Turn left
        ])
        command = np.zeros(4)
        t = 0
        delay = 1000

        print("Creating GUI viewer...")
        print("If this fails, try updating your graphics drivers")
        print()

        with create_viewer_with_fallbacks(m, d) as viewer:
            print("✓ GUI viewer created successfully!")
            print("Controls:")
            print("- Close window to exit")
            print("- Watch the robot move through different phases")
            print("- Press ESC in window to exit")
            print()

            start = time.time()

            # Configure viewer (optional improvements)
            try:
                # These settings can help with rendering issues
                viewer.opt.flags[mujoco.mjtVisFlag.mjVIS_CONTACTPOINT] = 0  # Disable contact points
                viewer.opt.flags[mujoco.mjtVisFlag.mjVIS_CONTACTFORCE] = 0   # Disable contact forces
                viewer.opt.flags[mujoco.mjtVisFlag.mjVIS_TRANSPARENT] = 0    # Disable transparency
                viewer.opt.frame = mujoco.mjtFrame.mjFRAME_WORLD           # World frame
                viewer.cam.distance = 3.0                                   # Camera distance
                viewer.cam.azimuth = 45.0                                  # Camera angle
                viewer.cam.elevation = -20.0                               # Camera elevation
            except:
                print("Note: Some viewer options may not be available in this MuJoCo version")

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

                # Apply control
                d.ctrl[0] = command[1]  # Front right
                d.ctrl[1] = command[0]  # Front left
                d.ctrl[2] = command[3]  # Back right
                d.ctrl[3] = command[2]  # Back left

                # Update viewer
                viewer.sync()

                # Maintain real-time pacing (but cap it to prevent issues)
                time_until_next_step = m.opt.timestep - (time.time() - step_start)
                if time_until_next_step > 0 and time_until_next_step < 0.016:  # Cap at ~60 FPS
                    time.sleep(time_until_next_step)

                # Status update every 100 steps
                if t % 100 == 0:
                    elapsed = time.time() - start
                    progress = min(100.0, (t / 20000.0) * 100)  # Cap at 100%
                    print("2d"
                          f"Phase: {phase} | "
                          f"Target: [{target_vel[0]:.1f}, {target_vel[1]:.1f}, {target_vel[2]:.1f}, {target_vel[3]:.1f}] | "
                          f"Actual: [{mobile_dot[0]:.1f}, {mobile_dot[1]:.1f}, {mobile_dot[2]:.1f}, {mobile_dot[3]:.1f}] | "
                          f"Pos: [{d.qpos[0]:.3f}, {d.qpos[1]:.3f}]")

                t += 1

                # Safety check: don't run forever
                if t > 25000:  # Extra buffer
                    print("Simulation reached maximum steps, exiting...")
                    break

    except KeyboardInterrupt:
        print("\nSimulation interrupted by user")
    except Exception as e:
        print(f"\nError during simulation: {e}")
        print("\nTroubleshooting tips:")
        print("1. Update your graphics drivers")
        print("2. Try running as administrator")
        print("3. Disable antivirus temporarily")
        print("4. Try a different graphics card (if available)")
        print("5. Use integrated graphics instead of dedicated GPU")
        import traceback
        traceback.print_exc()

    print("\nSimulation ended.")
    if 'start' in locals():
        total_time = time.time() - start
        if total_time > 0:
            print(".2f")
            print(f"Steps completed: {t}")
            if 'd' in locals():
                print(f"Final position: [{d.qpos[0]:.3f}, {d.qpos[1]:.3f}, {d.qpos[2]:.3f}]")

if __name__ == "__main__":
    main()

