#!/usr/bin/env python3
"""
Quick test for different MuJoCo rendering modes
"""

import os
import sys

def test_rendering_mode(mode_name, env_var=None):
    """Test a specific rendering mode"""
    print(f"\n=== Testing {mode_name} ===")

    # Set environment variable if specified
    if env_var:
        os.environ['MUJOCO_GL'] = env_var
        print(f"Set MUJOCO_GL={env_var}")

    try:
        import mujoco
        print("✓ MuJoCo imported")

        # Load model
        m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        d = mujoco.MjData(m)
        print("✓ Model loaded")

        # Try to create viewer
        print("Creating viewer...")
        viewer = mujoco.viewer.launch_passive(m, d, show=False)
        viewer.close()
        print(f"✓ {mode_name} works!")
        return True

    except Exception as e:
        print(f"✗ {mode_name} failed: {e}")
        return False

def main():
    print("MuJoCo Rendering Mode Test")
    print("=" * 30)

    modes_to_test = [
        ("Default OpenGL", None),
        ("Software Rendering", "software"),
        ("EGL Backend", "egl"),
    ]

    results = {}

    for mode_name, env_var in modes_to_test:
        results[mode_name] = test_rendering_mode(mode_name, env_var)

    print("\n" + "=" * 30)
    print("RESULTS SUMMARY:")
    print("=" * 30)

    for mode_name, success in results.items():
        status = "✅ WORKS" if success else "❌ FAILED"
        print("15")

    working_modes = [mode for mode, success in results.items() if success]

    print("\nRECOMMENDATIONS:")
    if working_modes:
        print(f"✅ Use one of these working modes: {', '.join(working_modes)}")
        if "Software Rendering" in working_modes:
            print("   Run: set MUJOCO_GL=software && python summit_test_gui_fixed.py")
        elif "EGL Backend" in working_modes:
            print("   Run: set MUJOCO_GL=egl && python summit_test_gui_fixed.py")
        else:
            print("   Run: python summit_test_gui_fixed.py")
    else:
        print("❌ No rendering modes work")
        print("   Use the pure version: python summit_test_pure.py --save-data")

if __name__ == "__main__":
    main()

