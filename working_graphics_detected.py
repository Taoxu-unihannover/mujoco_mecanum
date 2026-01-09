#!/usr/bin/env python3
"""
Working graphics script for your environment
Generated based on diagnostic results
"""

import os
# Set graphics backend (current: glfw)
os.environ['MUJOCO_GL'] = 'glfw'

import mujoco
import mujoco.viewer
import numpy as np
import time

def main():
    print("Working graphics script")
    print("Environment: glfw backend")
    print("Display: :0")

    # Load model
    m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
    d = mujoco.MjData(m)

    print(f"Model loaded: {m.nq} DOF, {m.nu} actuators")

    try:
        with mujoco.viewer.launch_passive(
            m, d,
            show_left_ui=False,
            show_right_ui=False
        ) as viewer:

            print("SUCCESS: Graphics window should be visible!")
            print("Close the window to exit")

            # Simple animation
            for i in range(200):
                d.ctrl[0] = 0.2  # Simple forward motion
                d.ctrl[1] = 0.2
                d.ctrl[2] = 0.2
                d.ctrl[3] = 0.2

                mujoco.mj_step(m, d)
                viewer.sync()

                if i % 50 == 0:
                    pos = d.qpos[:3]
                    print(f"Step {i}: Position [{pos[0]:.3f}, {pos[1]:.3f}, {pos[2]:.3f}]")

                time.sleep(0.05)

            print("Animation completed successfully!")

    except Exception as e:
        print(f"Graphics failed: {e}")
        print("Try running the diagnostic again")

if __name__ == "__main__":
    main()
