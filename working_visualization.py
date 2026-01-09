#!/usr/bin/env python3
"""
Working MuJoCo Mecanum Wheel Visualization
Fixed resolution and rendering issues
"""

import os
# Set graphics backend with safe settings
os.environ['MUJOCO_GL'] = 'glfw'

import mujoco
import mujoco.viewer
import numpy as np
import time

class WorkingMecanumVisualizer:
    def __init__(self):
        """Initialize the visualizer"""
        print("Initializing Working Mecanum Wheel Visualizer...")

        # Load model
        self.m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        self.d = mujoco.MjData(self.m)

        print(f"Model loaded: {self.m.nq} DOF, {self.m.nu} actuators")

        # Movement patterns with lower speeds for stability
        self.patterns = {
            'stop': {'name': 'Stop', 'vel': [0, 0, 0, 0]},
            'forward': {'name': 'Forward', 'vel': [0.3, 0.3, 0.3, 0.3]},
            'strafe_left': {'name': 'Strafe Left', 'vel': [-0.3, 0.3, 0.3, -0.3]},
            'rotate_left': {'name': 'Rotate Left', 'vel': [0.3, -0.3, 0.3, -0.3]},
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
        """Run visualization with safe settings"""
        print("\nStarting working visualization...")
        print("This version uses conservative settings for better compatibility")

        try:
            # Launch viewer with minimal settings
            with mujoco.viewer.launch_passive(
                self.m,
                self.d,
                show_left_ui=False,
                show_right_ui=False  # Disable UI to reduce rendering load
            ) as viewer:

                print("Viewer launched successfully!")
                print("You should now see a clear 3D robot visualization")
                print("Controls: Close window to exit")

                start_time = time.time()

                while viewer.is_running():
                    # Update control
                    self.update_control()

                    # Step simulation
                    mujoco.mj_step(self.m, self.d)

                    # Update viewer
                    viewer.sync()

                    # Pattern switching (every 200 steps = 4 seconds at 50 fps)
                    self.step_count += 1
                    if self.step_count % 200 == 0:
                        self.current_pattern_idx += 1
                        pattern = self.get_current_pattern()
                        print(f"\nSwitched to: {pattern['name']}")

                    # Status update (every 50 steps = 1 second)
                    if self.step_count % 50 == 0:
                        pos = self.d.qpos[:3]
                        pattern_name = self.get_current_pattern()['name']
                        elapsed = time.time() - start_time
                        print(".1f"
                              f"Pattern: {pattern_name} | "
                              ".3f")

                    # Control frame rate (20 FPS for stability)
                    time.sleep(0.05)

                print("\nVisualization completed successfully!")

        except Exception as e:
            print(f"Visualization failed: {e}")
            print("Trying simplified fallback...")

            # Fallback: just run simulation loop without viewer
            self.run_text_only_demo()

    def run_text_only_demo(self):
        """Run a text-based demo if graphics fail"""
        print("Running text-based demonstration...")

        pattern_names = list(self.patterns.keys())

        for pattern_name in pattern_names:
            pattern = self.patterns[pattern_name]
            print(f"\n=== {pattern['name']} ===")

            # Reset simulation
            mujoco.mj_resetData(self.m, self.d)

            # Run pattern for 100 steps
            for step in range(100):
                # Apply control
                for i in range(4):
                    self.d.ctrl[i] = pattern['vel'][i]

                mujoco.mj_step(self.m, self.d)

                # Show progress
                if step % 25 == 0:
                    pos = self.d.qpos[:3]
                    wheel_vels = [self.d.qvel[19], self.d.qvel[6], self.d.qvel[45], self.d.qvel[32]]
                    print(f"  Step {step}: Pos[{pos[0]:.3f}, {pos[1]:.3f}, {pos[2]:.3f}] "
                          f"Wheels: {wheel_vels[0]:.2f}, {wheel_vels[1]:.2f}, {wheel_vels[2]:.2f}, {wheel_vels[3]:.2f}")

        print("\nText demo completed!")

def test_basic_renderer():
    """Test basic renderer functionality"""
    print("=== Testing Basic Renderer ===")

    try:
        m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        d = mujoco.MjData(m)

        # Use smaller resolution to avoid framebuffer issues
        from mujoco import renderer
        render = renderer.Renderer(m, width=320, height=240)
        print("[OK] Renderer created with safe resolution")

        # Test rendering
        render.update_scene()
        rgb = render.render()
        print(f"[OK] Render successful, shape: {rgb.shape}")

        render.close()
        return True

    except Exception as e:
        print(f"[FAIL] Renderer test failed: {e}")
        return False

def main():
    """Main function"""
    print("Working MuJoCo Mecanum Wheel Visualization")
    print("=" * 55)
    print("This version uses conservative settings to avoid display corruption")

    # Test renderer first
    renderer_ok = test_basic_renderer()

    try:
        visualizer = WorkingMecanumVisualizer()
        visualizer.run_visualization()

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
