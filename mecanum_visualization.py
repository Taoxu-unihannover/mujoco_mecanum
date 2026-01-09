#!/usr/bin/env python3
"""
Advanced MuJoCo Mecanum Wheel Visualization
Shows different movement patterns with real-time graphics
"""

import os
# Set graphics backend
os.environ['MUJOCO_GL'] = 'glfw'

import mujoco
import mujoco.viewer
import numpy as np
import time

class MecanumVisualizer:
    def __init__(self):
        """Initialize the visualizer"""
        print("Initializing Mecanum Wheel Visualizer...")

        # Load model
        self.m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        self.d = mujoco.MjData(self.m)

        print(f"Model loaded: {self.m.nq} DOF, {self.m.nu} actuators")

        # Movement patterns
        self.patterns = {
            'stop': {'name': 'Stop', 'vel': [0, 0, 0, 0], 'duration': 100},
            'forward': {'name': 'Forward', 'vel': [1, 1, 1, 1], 'duration': 200},
            'backward': {'name': 'Backward', 'vel': [-1, -1, -1, -1], 'duration': 200},
            'left': {'name': 'Strafe Left', 'vel': [-1, 1, 1, -1], 'duration': 200},
            'right': {'name': 'Strafe Right', 'vel': [1, -1, -1, 1], 'duration': 200},
            'rotate_left': {'name': 'Rotate Left', 'vel': [1, -1, 1, -1], 'duration': 200},
            'rotate_right': {'name': 'Rotate Right', 'vel': [-1, 1, -1, 1], 'duration': 200},
            'diagonal': {'name': 'Diagonal', 'vel': [1, 0, 0, 1], 'duration': 200},
        }

        self.current_pattern = 0
        self.pattern_step = 0
        self.total_steps = 0

    def get_current_pattern(self):
        """Get current movement pattern"""
        pattern_names = list(self.patterns.keys())
        pattern_name = pattern_names[self.current_pattern % len(pattern_names)]
        return self.patterns[pattern_name]

    def update_control(self):
        """Update robot control based on current pattern"""
        pattern = self.get_current_pattern()

        # Apply control to wheels
        for i in range(4):
            self.d.ctrl[i] = pattern['vel'][i] * 0.5  # Scale down for stability

    def run_visualization(self):
        """Run the visualization"""
        print("\nStarting visualization...")
        print("Movement patterns will cycle automatically")
        print("Close the window to exit")

        try:
            with mujoco.viewer.launch_passive(self.m, self.d) as viewer:
                print("Viewer launched! You should see the robot moving.")

                start_time = time.time()

                while viewer.is_running():
                    # Update control
                    self.update_control()

                    # Step simulation
                    mujoco.mj_step(self.m, self.d)

                    # Update viewer
                    viewer.sync()

                    # Check if we need to switch patterns
                    self.pattern_step += 1
                    pattern = self.get_current_pattern()

                    if self.pattern_step >= pattern['duration']:
                        self.current_pattern += 1
                        self.pattern_step = 0
                        print(f"\nSwitching to: {self.get_current_pattern()['name']}")

                    # Status update
                    self.total_steps += 1
                    if self.total_steps % 100 == 0:
                        pos = self.d.qpos[:3]
                        pattern_name = self.get_current_pattern()['name']
                        elapsed = time.time() - start_time
                        print(".1f"
                              f"Pattern: {pattern_name} | "
                              ".3f")

                    # Control frame rate
                    time.sleep(0.01)

                print("\nVisualization completed!")

        except KeyboardInterrupt:
            print("\nVisualization interrupted by user")
        except Exception as e:
            print(f"\nVisualization failed: {e}")
            print("Trying fallback mode...")

            # Fallback: run simulation without viewer
            self.run_headless_demo()

    def run_headless_demo(self):
        """Run a demo without graphics"""
        print("Running headless demonstration...")

        pattern_names = list(self.patterns.keys())
        total_patterns = len(pattern_names)

        for i, pattern_name in enumerate(pattern_names):
            pattern = self.patterns[pattern_name]
            print(f"\nPattern {i+1}/{total_patterns}: {pattern['name']}")

            # Reset position
            mujoco.mj_resetData(self.m, self.d)

            # Run pattern
            for step in range(pattern['duration']):
                # Apply control
                for j in range(4):
                    self.d.ctrl[j] = pattern['vel'][j] * 0.3

                mujoco.mj_step(self.m, self.d)

                if step % 50 == 0:
                    pos = self.d.qpos[:3]
                    print(f"  Step {step}: [{pos[0]:.3f}, {pos[1]:.3f}, {pos[2]:.3f}]")

        print("\nHeadless demo completed!")

def main():
    """Main function"""
    print("MuJoCo Mecanum Wheel Advanced Visualization")
    print("=" * 60)
    print("This script demonstrates various mecanum wheel movement patterns")
    print("with real-time 3D visualization.")
    print()

    try:
        visualizer = MecanumVisualizer()
        visualizer.run_visualization()

    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
