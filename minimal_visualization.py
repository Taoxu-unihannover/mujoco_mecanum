#!/usr/bin/env python3
"""
Minimal MuJoCo visualization for WSL
"""

import os
# Force specific graphics backend
os.environ['MUJOCO_GL'] = 'glfw'

import mujoco
import mujoco.viewer
import numpy as np
import time

def main():
    print("Starting minimal visualization...")

    # Load model
    m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
    d = mujoco.MjData(m)

    print(f"Model loaded: {m.nq} DOF, {m.nu} actuators")

    try:
        # Try to launch viewer
        with mujoco.viewer.launch_passive(m, d) as viewer:
            print("Viewer launched successfully!")

            # Simple control loop
            start_time = time.time()
            step_count = 0

            while viewer.is_running() and step_count < 1000:
                # Simple oscillating control
                t = step_count * 0.01
                d.ctrl[0] = 0.5 * np.sin(t)      # front_right
                d.ctrl[1] = 0.5 * np.sin(t)      # front_left
                d.ctrl[2] = 0.5 * np.sin(t)      # rear_right
                d.ctrl[3] = 0.5 * np.sin(t)      # rear_left

                mujoco.mj_step(m, d)
                viewer.sync()

                step_count += 1
                if step_count % 100 == 0:
                    pos = d.qpos[:3]
                    print(f"Step {step_count}: Position [{pos[0]:.3f}, {pos[1]:.3f}, {pos[2]:.3f}]")

                # Limit frame rate
                time.sleep(0.01)

            print("Visualization completed successfully!")

    except Exception as e:
        print(f"Visualization failed: {e}")
        print("Trying alternative approach...")

        # Fallback: just run simulation without viewer
        print("Running simulation without viewer...")
        for i in range(100):
            d.ctrl[0] = 0.1
            d.ctrl[1] = 0.1
            d.ctrl[2] = 0.1
            d.ctrl[3] = 0.1
            mujoco.mj_step(m, d)
            if i % 20 == 0:
                pos = d.qpos[:3]
                print(f"Step {i}: Position [{pos[0]:.3f}, {pos[1]:.3f}, {pos[2]:.3f}]")

if __name__ == "__main__":
    main()
