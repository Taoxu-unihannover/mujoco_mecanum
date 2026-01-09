#!/usr/bin/env python3
"""
≤‚ ‘Õº–Œ∫Û∂À
"""

import os
import sys

backend = sys.argv[1] if len(sys.argv) > 1 else 'glfw'
print(f"Testing backend: {backend}")

try:
    import mujoco
    print("MuJoCo imported successfully")

    m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
    d = mujoco.MjData(m)
    print("Model loaded successfully")

    # ≥¢ ‘¥¥Ω®‰÷»æ∆˜
    from mujoco import renderer
    r = renderer.Renderer(m, width=320, height=240)
    print("Renderer created successfully")

    r.close()
    print("SUCCESS")

except Exception as e:
    print(f"FAILED: {e}")
    sys.exit(1)
