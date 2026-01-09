#!/usr/bin/env python3
"""
Pure MuJoCo Summit Test - No Graphics Dependencies
This version runs completely headless with no OpenGL or rendering
"""

import time
import mujoco
import numpy as np
import argparse

# Parse command line arguments
parser = argparse.ArgumentParser(description='MuJoCo Summit Simulation (Pure Headless)')
parser.add_argument('--steps', type=int, default=20000, help='Number of simulation steps')
parser.add_argument('--log-interval', type=int, default=100, help='Logging interval')
parser.add_argument('--save-data', action='store_true', help='Save simulation data to CSV')
args = parser.parse_args()

def main():
    print("=== Pure MuJoCo Summit Simulation ===")
    print("No graphics dependencies - runs completely headless")
    print(f"Planning to run {args.steps} steps with logging every {args.log_interval} steps")
    print()

    try:
        # Load model
        print("Loading MuJoCo model...")
        m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        d = mujoco.MjData(m)
        print(f"✓ Model loaded successfully ({m.nq} DoF, {m.nu} actuators)")
        print()

        # Simulation parameters
        mobile_kv = 200.0
        mobile_dot = np.zeros(4)
        target_vel_list = np.array([
            [1, 1, 1, 1],        # Forward
            [1.5, -1.5, -1.5, 1.5],  # Turn
            [-1, -1, -1, -1],     # Backward
            [-1.5, 1.5, 1.5, -1.5]   # Turn other way
        ])
        command = np.zeros(4)
        delay = 1000

        # Data storage for saving
        if args.save_data:
            sim_data = {
                'time': [],
                'target_vel': [],
                'actual_vel': [],
                'control_force': [],
                'position': []
            }

        print("Starting simulation...")
        start_time = time.time()

        # Main simulation loop
        for t in range(args.steps):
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

            # Apply control
            d.ctrl[0] = command[1]  # Front right
            d.ctrl[1] = command[0]  # Front left
            d.ctrl[2] = command[3]  # Back right
            d.ctrl[3] = command[2]  # Back left

            # Store data if requested
            if args.save_data:
                sim_data['time'].append(t * m.opt.timestep)
                sim_data['target_vel'].append(target_vel.copy())
                sim_data['actual_vel'].append(mobile_dot.copy())
                sim_data['control_force'].append(command.copy())
                sim_data['position'].append(d.qpos[:3].copy())  # x, y, z position

            # Logging
            if t % args.log_interval == 0:
                elapsed = time.time() - start_time
                progress = (t + 1) / args.steps * 100
                print("2d"
                      f"Phase: {phase} | "
                      ".2f"
                      ".2f"
                      f"Pos: [{d.qpos[0]:.3f}, {d.qpos[1]:.3f}, {d.qpos[2]:.3f}]")

            # Maintain real-time pacing (optional)
            time_until_next_step = m.opt.timestep - (time.time() - step_start)
            if time_until_next_step > 0 and time_until_next_step < 0.1:  # Cap at 100ms
                time.sleep(time_until_next_step)

        # Simulation complete
        total_time = time.time() - start_time
        print()
        print("=== Simulation Complete ===")
        print(".2f")
        print(".1f")
        print(f"Final position: [{d.qpos[0]:.3f}, {d.qpos[1]:.3f}, {d.qpos[2]:.3f}]")

        # Save data if requested
        if args.save_data:
            print("\nSaving simulation data...")
            import pandas as pd

            # Convert to DataFrame
            df_data = {
                'time': sim_data['time'],
                'target_vel_fl': [v[0] for v in sim_data['target_vel']],
                'target_vel_fr': [v[1] for v in sim_data['target_vel']],
                'target_vel_bl': [v[2] for v in sim_data['target_vel']],
                'target_vel_br': [v[3] for v in sim_data['target_vel']],
                'actual_vel_fl': [v[0] for v in sim_data['actual_vel']],
                'actual_vel_fr': [v[1] for v in sim_data['actual_vel']],
                'actual_vel_bl': [v[2] for v in sim_data['actual_vel']],
                'actual_vel_br': [v[3] for v in sim_data['actual_vel']],
                'control_fl': [v[0] for v in sim_data['control_force']],
                'control_fr': [v[1] for v in sim_data['control_force']],
                'control_bl': [v[2] for v in sim_data['control_force']],
                'control_br': [v[3] for v in sim_data['control_force']],
                'pos_x': [p[0] for p in sim_data['position']],
                'pos_y': [p[1] for p in sim_data['position']],
                'pos_z': [p[2] for p in sim_data['position']]
            }

            df = pd.DataFrame(df_data)
            df.to_csv('summit_simulation_data.csv', index=False)
            print("✓ Data saved to 'summit_simulation_data.csv'")

        print("\n✅ Simulation completed successfully!")

    except Exception as e:
        print(f"\n❌ Error during simulation: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0

if __name__ == "__main__":
    exit(main())

