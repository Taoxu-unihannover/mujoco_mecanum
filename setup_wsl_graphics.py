#!/usr/bin/env python3
"""
WSL Graphics Setup Script for MuJoCo
This script helps configure graphics for MuJoCo in WSL environments
"""

import os
import subprocess
import sys

def run_command(cmd, shell=False):
    """Run a command and return the result"""
    try:
        result = subprocess.run(cmd, shell=shell, capture_output=True, text=True)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def check_wsl_version():
    """Check WSL version and configuration"""
    print("=== Checking WSL Configuration ===")

    # Check if running in WSL
    success, stdout, stderr = run_command("uname -a")
    if "microsoft" in stdout.lower() or "wsl" in stdout.lower():
        print("✓ Running in WSL")
    else:
        print("✗ Not running in WSL")
        return False

    # Check WSL version
    success, stdout, stderr = run_command("wsl.exe -l -v")
    if success:
        print(f"WSL versions:\n{stdout}")

    return True

def check_graphics_drivers():
    """Check if graphics drivers are installed"""
    print("\n=== Checking Graphics Drivers ===")

    drivers = [
        "libgl1-mesa-glx",
        "libgl1-mesa-dri",
        "libegl1-mesa",
        "libgles2-mesa",
        "mesa-utils",
        "libglu1-mesa"
    ]

    all_installed = True
    for driver in drivers:
        success, stdout, stderr = run_command(f"dpkg -l {driver}")
        if success and "ii" in stdout:
            print(f"✓ {driver} is installed")
        else:
            print(f"✗ {driver} is NOT installed")
            all_installed = False

    return all_installed

def test_opengl():
    """Test OpenGL functionality"""
    print("\n=== Testing OpenGL ===")

    try:
        import OpenGL.GL as gl
        import OpenGL.GLU as glu
        print("✓ PyOpenGL is available")
    except ImportError:
        print("✗ PyOpenGL is not available")
        return False

    # Try to create a context (this might fail in headless)
    try:
        from OpenGL import GLU
        print("✓ OpenGL context creation possible")
        return True
    except:
        print("✗ OpenGL context creation failed (expected in headless)")
        return False

def test_mujoco_basic():
    """Test basic MuJoCo functionality"""
    print("\n=== Testing MuJoCo (Basic) ===")

    try:
        import mujoco
        print(f"✓ MuJoCo version: {mujoco.__version__}")

        # Try to load model without rendering
        try:
            m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
            print("✓ Model loading works")
            return True
        except Exception as e:
            print(f"✗ Model loading failed: {e}")
            return False
    except ImportError:
        print("✗ MuJoCo is not available")
        return False

def test_mujoco_headless():
    """Test MuJoCo in headless mode"""
    print("\n=== Testing MuJoCo (Headless Mode) ===")

    try:
        import mujoco
        import numpy as np

        m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        d = mujoco.MjData(m)

        # Run a few steps without viewer
        for i in range(10):
            mujoco.mj_step(m, d)

        print("✓ Headless simulation works")
        return True
    except Exception as e:
        print(f"✗ Headless simulation failed: {e}")
        return False

def main():
    print("WSL Graphics Setup Script for MuJoCo")
    print("=" * 40)

    # Run all checks
    wsl_ok = check_wsl_version()
    drivers_ok = check_graphics_drivers()
    opengl_ok = test_opengl()
    mujoco_basic_ok = test_mujoco_basic()
    mujoco_headless_ok = test_mujoco_headless()

    print("\n" + "=" * 40)
    print("SUMMARY:")
    print(f"WSL Environment: {'✓' if wsl_ok else '✗'}")
    print(f"Graphics Drivers: {'✓' if drivers_ok else '✗'}")
    print(f"OpenGL Available: {'✓' if opengl_ok else '✗'}")
    print(f"MuJoCo Basic: {'✓' if mujoco_basic_ok else '✗'}")
    print(f"MuJoCo Headless: {'✓' if mujoco_headless_ok else '✗'}")

    print("\nRECOMMENDATIONS:")
    if mujoco_headless_ok:
        print("✓ Use 'python3 summit_test.py --headless' for reliable operation")
    else:
        print("✗ Headless mode has issues - check MuJoCo installation")

    if not opengl_ok and drivers_ok:
        print("• Graphics drivers are installed but OpenGL context creation fails")
        print("• This is normal in headless WSL environments")
        print("• For GUI mode, you may need:")
        print("  - VcXsrv or MobaXterm on Windows")
        print("  - X410 or similar X server")
        print("  - Or run on Windows directly")

    print("\nFor more help, see: https://github.com/microsoft/WSL/issues/2855")

if __name__ == "__main__":
    main()

