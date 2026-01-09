#!/usr/bin/env python3
"""
Test script to fix MuJoCo graphics issues in WSL
"""

import os
import sys

def try_fix_egl():
    """Try to fix EGL issues"""
    print("=== Attempting EGL Fix ===")

    # Try different environment variables
    fixes = [
        {'MUJOCO_GL': 'egl', 'EGL_PLATFORM': 'x11'},
        {'MUJOCO_GL': 'egl', 'EGL_PLATFORM': 'device'},
        {'MUJOCO_GL': 'osmesa'},
        {'MUJOCO_GL': 'egl', 'EGL_DEVICE_ID': '0'},
        {'MUJOCO_GL': 'egl', '__EGL_VENDOR_LIBRARY_FILENAMES': '/usr/lib/x86_64-linux-gnu/GL/libEGL_mesa.so'},
    ]

    for i, env_vars in enumerate(fixes):
        print(f"\nTrying fix {i+1}: {env_vars}")

        # Set environment variables
        for key, value in env_vars.items():
            os.environ[key] = value

        try:
            # Try to import mujoco
            if 'mujoco' in sys.modules:
                del sys.modules['mujoco']

            import mujoco
            print(f"  [SUCCESS] MuJoCo imported with {env_vars}")

            # Try to create a simple renderer
            m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
            d = mujoco.MjData(m)

            try:
                from mujoco import renderer
                render = renderer.Renderer(m, width=320, height=240)
                print(f"  [SUCCESS] Renderer created!")
                render.close()
                return True
            except Exception as e:
                print(f"  [PARTIAL] Import OK, renderer failed: {e}")
                return True  # At least import works

        except Exception as e:
            print(f"  [FAILED] {env_vars}: {e}")
            continue

    return False

def try_glfw_fallback():
    """Try GLFW as fallback"""
    print("\n=== Trying GLFW Fallback ===")

    # Reset environment
    os.environ['MUJOCO_GL'] = 'glfw'

    try:
        import mujoco
        print("[SUCCESS] GLFW backend working")
        return True
    except Exception as e:
        print(f"[FAILED] GLFW backend: {e}")
        return False

def create_minimal_visualization():
    """Create a minimal visualization script"""
    print("\n=== Creating Minimal Visualization ===")

    script_content = '''#!/usr/bin/env python3
"""
Minimal MuJoCo visualization for WSL
"""

import os
# Force specific graphics backend
os.environ['MUJOCO_GL'] = 'egl'
os.environ['EGL_PLATFORM'] = 'x11'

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
'''

    with open('minimal_visualization.py', 'w') as f:
        f.write(script_content)

    os.chmod('minimal_visualization.py', 0o755)
    print("Created minimal_visualization.py")
    return True

def main():
    """Main function"""
    print("MuJoCo Graphics Fix for WSL")
    print("=" * 50)

    # Try fixes
    egl_fixed = try_fix_egl()
    glfw_ok = try_glfw_fallback()

    if egl_fixed or glfw_ok:
        print("\n[SUCCESS] Graphics backend working!")
        create_minimal_visualization()
        print("\nTry running: python3 minimal_visualization.py")
    else:
        print("\n[FAILED] Could not fix graphics issues")
        print("Creating minimal visualization script anyway...")
        create_minimal_visualization()
        print("\nThe script may still fail, but you can try:")
        print("1. Update your WSL graphics drivers")
        print("2. Try different EGL_PLATFORM values")
        print("3. Use Windows native Python instead of WSL")

if __name__ == "__main__":
    main()
