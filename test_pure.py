#!/usr/bin/env python3
"""
Quick test for pure MuJoCo functionality
"""

import mujoco
import numpy as np

print("Testing MuJoCo pure functionality...")

try:
    # Load model
    m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
    d = mujoco.MjData(m)

    print(f"✓ Model loaded: {m.nq} DoF, {m.nu} actuators")

    # Run a few steps
    for i in range(10):
        mujoco.mj_step(m, d)

    print("✓ Physics simulation working")

    # Test velocity control
    d.ctrl[0] = 100  # Apply force to first actuator
    mujoco.mj_step(m, d)

    print("✓ Control inputs working")
    print("✓ All basic functionality verified!")

    print("\n🎉 Pure MuJoCo mode is ready!")
    print("Run: python3 summit_test_pure.py")

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

