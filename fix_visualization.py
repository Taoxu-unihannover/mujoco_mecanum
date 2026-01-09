#!/usr/bin/env python3
"""
Fixed MuJoCo Mecanum Wheel Visualization with proper rendering
"""

import os
# Try different graphics backends and settings
os.environ['MUJOCO_GL'] = 'glfw'
os.environ['MESA_GL_VERSION_OVERRIDE'] = '3.3'
os.environ['MESA_GLSL_VERSION_OVERRIDE'] = '330'

import mujoco
import mujoco.viewer
import numpy as np
import time

def test_renderer():
    """Test different renderer configurations"""
    print("=== Testing Renderer Configurations ===")

    m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
    d = mujoco.MjData(m)

    # Test 1: Basic renderer
    try:
        from mujoco import renderer
        render = renderer.Renderer(m, width=800, height=600)
        print("[OK] Basic renderer created")

        # Test rendering
        render.update_scene()
        rgb = render.render()
        print(f"[OK] Render successful, shape: {rgb.shape}")

        render.close()
        return True
    except Exception as e:
        print(f"[FAIL] Renderer test failed: {e}")
        return False

def create_fixed_visualization():
    """Create a fixed visualization script"""
    script_content = '''#!/usr/bin/env python3
"""
Fixed MuJoCo Mecanum Wheel Visualization
"""

import os
# Optimized graphics settings
os.environ['MUJOCO_GL'] = 'glfw'
os.environ['MESA_GL_VERSION_OVERRIDE'] = '3.3'
os.environ['MESA_GLSL_VERSION_OVERRIDE'] = '330'

import mujoco
import mujoco.viewer
import numpy as np
import time

class FixedMecanumVisualizer:
    def __init__(self):
        """Initialize with better settings"""
        print("Initializing Fixed Mecanum Wheel Visualizer...")

        # Load model
        self.m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        self.d = mujoco.MjData(self.m)

        print(f"Model loaded: {self.m.nq} DOF, {self.m.nu} actuators")

        # Movement patterns
        self.patterns = {
            'forward': {'name': 'Forward', 'vel': [0.5, 0.5, 0.5, 0.5]},
            'strafe_left': {'name': 'Strafe Left', 'vel': [-0.5, 0.5, 0.5, -0.5]},
            'rotate_left': {'name': 'Rotate Left', 'vel': [0.5, -0.5, 0.5, -0.5]},
            'diagonal': {'name': 'Diagonal', 'vel': [0.5, 0, 0, 0.5]},
        }

        self.current_pattern_idx = 0
        self.step_count = 0

    def get_current_pattern(self):
        pattern_names = list(self.patterns.keys())
        return self.patterns[pattern_names[self.current_pattern_idx % len(pattern_names)]]

    def update_control(self):
        """Update control with current pattern"""
        pattern = self.get_current_pattern()
        for i in range(4):
            self.d.ctrl[i] = pattern['vel'][i]

    def run_visualization(self):
        """Run visualization with better settings"""
        print("\\nStarting fixed visualization...")

        try:
            # Launch viewer with specific settings
            with mujoco.viewer.launch_passive(
                self.m,
                self.d,
                show_left_ui=False,
                show_right_ui=True
            ) as viewer:

                print("Viewer launched successfully!")
                print("Controls:")
                print("  SPACE: Switch movement pattern")
                print("  Close window to exit")

                start_time = time.time()

                while viewer.is_running():
                    # Update control
                    self.update_control()

                    # Step simulation
                    mujoco.mj_step(self.m, self.d)

                    # Update viewer
                    viewer.sync()

                    # Pattern switching (every 300 steps)
                    self.step_count += 1
                    if self.step_count % 300 == 0:
                        self.current_pattern_idx += 1
                        pattern = self.get_current_pattern()
                        print(f"Switched to: {pattern['name']}")

                    # Status update
                    if self.step_count % 100 == 0:
                        pos = self.d.qpos[:3]
                        pattern_name = self.get_current_pattern()['name']
                        elapsed = time.time() - start_time
                        print(".1f"
                              f"Pattern: {pattern_name} | "
                              ".3f")

                    # Control frame rate
                    time.sleep(0.02)

                print("\\nVisualization completed successfully!")

        except Exception as e:
            print(f"Visualization failed: {e}")
            import traceback
            traceback.print_exc()

def main():
    """Main function"""
    print("Fixed MuJoCo Mecanum Wheel Visualization")
    print("=" * 50)

    try:
        visualizer = FixedMecanumVisualizer()
        visualizer.run_visualization()
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
'''

    with open('fixed_visualization.py', 'w') as f:
        f.write(script_content)

    os.chmod('fixed_visualization.py', 0o755)
    print("Created fixed_visualization.py with improved rendering settings")
    return True

def main():
    """Main function"""
    print("MuJoCo Visualization Fix Tool")
    print("=" * 50)

    # Test renderer
    renderer_ok = test_renderer()

    # Create fixed visualization
    create_fixed_visualization()

    if renderer_ok:
        print("\\n[SUCCESS] Renderer working!")
        print("Try running: python3 fixed_visualization.py")
        print("\\nIf still having issues, try:")
        print("1. export LIBGL_ALWAYS_SOFTWARE=1")
        print("2. Use different MUJOCO_GL backend")
        print("3. Check graphics drivers")
    else:
        print("\\n[WARNING] Renderer issues detected")
        print("The fixed script may still have problems")

if __name__ == "__main__":
    main()
