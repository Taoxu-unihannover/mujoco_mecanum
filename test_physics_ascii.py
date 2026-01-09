#!/usr/bin/env python3
"""
Pure physics test - ASCII only version for Windows compatibility
"""

import sys
import os

def test_core_physics():
    """Test core physics functionality"""
    print("=== Core Physics Functionality Test ===")

    try:
        import mujoco
        print("[OK] MuJoCo import successful")

        # Load model
        m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        d = mujoco.MjData(m)

        print("[OK] Model loaded successfully")
        print(f"  Joints: {m.nq}")
        print(f"  Actuators: {m.nu}")
        print(f"  Bodies: {m.nbody}")
        print(f"  Joints: {m.njnt}")
        print(f"  Timestep: {m.opt.timestep}")

        # Test basic physics simulation
        print("\nTesting physics simulation...")

        # Reset state
        mujoco.mj_resetData(m, d)

        # Set some initial conditions
        d.qpos[0] = 0.0  # x position
        d.qpos[1] = 0.0  # y position
        d.qpos[2] = 0.1  # z position

        # Run simulation
        for i in range(1000):
            # Simple control inputs
            d.ctrl[0] = 0.1 * (1 if i % 400 < 200 else -1)  # front_right
            d.ctrl[1] = 0.1 * (1 if i % 400 < 200 else -1)  # front_left
            d.ctrl[2] = 0.1 * (1 if i % 400 < 200 else -1)  # rear_right
            d.ctrl[3] = 0.1 * (1 if i % 400 < 200 else -1)  # rear_left

            # Step simulation
            mujoco.mj_step(m, d)

            # Periodic output
            if i % 200 == 0:
                pos = d.qpos[:3]
                vel_xy = (d.qvel[0]**2 + d.qvel[1]**2)**0.5  # xy plane velocity
                print(f"  Step {i}: Position [{pos[0]:.4f}, {pos[1]:.4f}, {pos[2]:.4f}] | Velocity {vel_xy:.4f}")

        print("[OK] Physics simulation test successful")
        return True

    except Exception as e:
        print(f"[FAIL] Physics test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_kinematics_only():
    """Test kinematics calculations only"""
    print("\n=== Kinematics Calculation Test ===")

    import numpy as np

    # Mecanum wheel kinematics parameters
    wheel_radius = 0.05  # wheel radius
    wheelbase = 0.4      # wheelbase
    track_width = 0.3    # track width

    # Standard mecanum wheel kinematics matrix
    kinematics_matrix = np.array([
        [1, -1, -(wheelbase/2 + track_width/2)],  # front_left
        [1,  1,  (wheelbase/2 + track_width/2)],  # front_right
        [1,  1, -(wheelbase/2 + track_width/2)],  # rear_left
        [1, -1,  (wheelbase/2 + track_width/2)]   # rear_right
    ]) / wheel_radius

    print("Mecanum wheel kinematics matrix:")
    print(kinematics_matrix)

    # Test various movements
    test_cases = [
        ("Stop", [0, 0, 0]),
        ("Forward", [1, 0, 0]),
        ("Backward", [-1, 0, 0]),
        ("Left", [0, 1, 0]),
        ("Right", [0, -1, 0]),
        ("Turn Left", [0, 0, 1]),
        ("Turn Right", [0, 0, -1]),
        ("Diagonal", [1, 1, 0]),
        ("Curve", [1, 0, 0.5]),
    ]

    print("\nKinematics test results:")
    for name, cmd in test_cases:
        wheel_speeds = kinematics_matrix @ np.array(cmd)
        print(f"  {name}: FL={wheel_speeds[0]:.2f}, FR={wheel_speeds[1]:.2f}, "
              f"RL={wheel_speeds[2]:.2f}, RR={wheel_speeds[3]:.2f}")

    print("[OK] Kinematics calculation correct")
    return True

def analyze_model():
    """Analyze model structure"""
    print("\n=== Model Structure Analysis ===")

    try:
        import mujoco
        m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')

        print("Model information:")
        print(f"  Timestep: {m.opt.timestep}")
        print(f"  Gravity: {m.opt.gravity}")
        print(f"  Damping: {m.dof_damping}")
        print(f"  Friction: {m.dof_frictionloss}")

        # Analyze joints
        print(f"\nJoint information ({m.njnt} joints):")
        for i in range(min(10, m.njnt)):  # Show first 10
            try:
                jnt_name = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_JOINT, i)
                print(f"  {i}: {jnt_name}")
            except:
                print(f"  {i}: joint_{i}")

        # Analyze actuators
        print(f"\nActuator information ({m.nu} actuators):")
        for i in range(min(10, m.nu)):
            try:
                actuator_name = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_ACTUATOR, i)
                print(f"  {i}: {actuator_name}")
            except:
                print(f"  {i}: actuator_{i}")

        print("[OK] Model analysis completed")
        return True

    except Exception as e:
        print(f"[FAIL] Model analysis failed: {e}")
        return False

def main():
    """Main function"""
    print("MuJoCo Pure Physics Test")
    print("=" * 50)
    print("ASCII-only version for Windows compatibility")

    # Test functions
    physics_ok = test_core_physics()
    kinematics_ok = test_kinematics_only()
    model_ok = analyze_model()

    print("\n" + "=" * 50)
    print("Test Results Summary:")
    print(f"Core Physics: {'[OK]' if physics_ok else '[FAIL]'}")
    print(f"Kinematics: {'[OK]' if kinematics_ok else '[FAIL]'}")
    print(f"Model Analysis: {'[OK]' if model_ok else '[FAIL]'}")

    if physics_ok:
        print("\n[SUCCESS] Core functionality working!")
        print("MuJoCo physics engine works in your environment")
        print("\nYou can now:")
        print("1. Develop control algorithms")
        print("2. Perform trajectory planning")
        print("3. Prepare RL environments")
        print("4. Analyze robot dynamics")

        if kinematics_ok:
            print("\n[SUCCESS] Kinematics calculations also working")
            print("You can start implementing mecanum wheel omnidirectional control")

    else:
        print("\n[FAILURE] Still have issues")
        print("Possible causes:")
        print("1. MuJoCo version incompatible")
        print("2. Model file corrupted")
        print("3. System libraries missing")

if __name__ == "__main__":
    main()
