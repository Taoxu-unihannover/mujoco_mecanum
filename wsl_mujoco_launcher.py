#!/usr/bin/env python3
"""
WSL MuJoCo启动器 - 自动选择最佳渲染模式
"""

import os
import sys
import subprocess

def check_wsl_graphics():
    """检查WSL图形环境"""
    print("=== 检查WSL图形环境 ===")

    # 检查DISPLAY
    display = os.environ.get('DISPLAY')
    if display:
        print(f"✓ DISPLAY: {display}")
    else:
        print("✗ DISPLAY未设置")
        return False

    # 检查软件渲染器
    swrast_paths = [
        "/usr/lib/x86_64-linux-gnu/dri/swrast_dri.so",
        "/usr/lib/dri/swrast_dri.so",
        "/usr/lib64/dri/swrast_dri.so"
    ]

    swrast_exists = any(os.path.exists(path) for path in swrast_paths)
    if swrast_exists:
        print("✓ 软件渲染器可用")
    else:
        print("✗ 软件渲染器缺失")
        return False

    return True

def try_headless_mode():
    """尝试headless模式"""
    print("\n=== 尝试Headless模式 ===")

    try:
        # 设置headless环境
        env = os.environ.copy()
        env['MUJOCO_GL'] = 'offscreen'

        # 运行headless测试
        cmd = [sys.executable, 'summit_test.py', '--headless']
        result = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=30)

        if result.returncode == 0:
            print("✓ Headless模式成功")
            return True
        else:
            print("✗ Headless模式失败")
            print(f"错误: {result.stderr}")
            return False

    except subprocess.TimeoutExpired:
        print("✓ Headless模式运行中 (30秒超时)")
        return True
    except Exception as e:
        print(f"✗ Headless模式异常: {e}")
        return False

def try_software_rendering():
    """尝试软件渲染模式"""
    print("\n=== 尝试软件渲染模式 ===")

    try:
        # 设置软件渲染环境
        env = os.environ.copy()
        env['LIBGL_ALWAYS_SOFTWARE'] = '1'
        env['MUJOCO_GL'] = 'offscreen'
        env['__GLX_VENDOR_LIBRARY_NAME'] = 'mesa'

        # 运行软件渲染测试
        cmd = [sys.executable, 'summit_test.py', '--headless']
        result = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=30)

        if result.returncode == 0:
            print("✓ 软件渲染模式成功")
            return True
        else:
            print("✗ 软件渲染模式失败"            print(f"错误: {result.stderr[:200]}...")
            return False

    except subprocess.TimeoutExpired:
        print("✓ 软件渲染模式运行中 (30秒超时)")
        return True
    except Exception as e:
        print(f"✗ 软件渲染模式异常: {e}")
        return False

def try_pure_python_mode():
    """尝试纯Python模式"""
    print("\n=== 尝试纯Python模式 ===")

    try:
        cmd = [sys.executable, 'summit_test_pure.py', '--steps', '1000']
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)

        if result.returncode == 0:
            print("✓ 纯Python模式成功")
            return True
        else:
            print("✗ 纯Python模式失败"            return False

    except subprocess.TimeoutExpired:
        print("✓ 纯Python模式运行中 (30秒超时)")
        return True
    except Exception as e:
        print(f"✗ 纯Python模式异常: {e}")
        return False

def generate_launch_script(best_method):
    """生成启动脚本"""
    print(f"\n=== 生成启动脚本 (推荐: {best_method}) ===")

    script_content = f'''#!/bin/bash
# WSL MuJoCo启动脚本 - {best_method}模式

echo "启动MuJoCo仿真 ({best_method}模式)..."

'''

    if best_method == "headless":
        script_content += '''
export MUJOCO_GL=offscreen
python3 summit_test.py --headless
'''
    elif best_method == "software":
        script_content += '''
export LIBGL_ALWAYS_SOFTWARE=1
export MUJOCO_GL=offscreen
export __GLX_VENDOR_LIBRARY_NAME=mesa
python3 summit_test.py --headless
'''
    elif best_method == "pure_python":
        script_content += '''
python3 summit_test_pure.py --steps 20000
'''

    # 写入启动脚本
    with open('launch_mujoco.sh', 'w') as f:
        f.write(script_content)

    os.chmod('launch_mujoco.sh', 0o755)
    print("✓ 启动脚本已生成: launch_mujoco.sh")
    print("运行方法: ./launch_mujoco.sh")

def main():
    print("WSL MuJoCo自动配置工具")
    print("=" * 50)

    # 检查环境
    graphics_ok = check_wsl_graphics()

    # 尝试不同模式
    methods = [
        ("Headless", try_headless_mode),
        ("软件渲染", try_software_rendering),
        ("纯Python", try_pure_python_mode)
    ]

    successful_methods = []

    for name, test_func in methods:
        if test_func():
            successful_methods.append(name)

    # 选择最佳方法
    if successful_methods:
        best_method = successful_methods[0]  # 第一个成功的
        print(f"\n🎉 找到 {len(successful_methods)} 种可行方法")
        print(f"推荐使用: {best_method}")

        # 生成启动脚本
        method_map = {
            "Headless": "headless",
            "软件渲染": "software",
            "纯Python": "pure_python"
        }
        generate_launch_script(method_map.get(best_method, "headless"))

        print(f"\n立即运行 {best_method} 模式:")
        if best_method == "Headless":
            print("python3 summit_test.py --headless")
        elif best_method == "软件渲染":
            print("LIBGL_ALWAYS_SOFTWARE=1 MUJOCO_GL=offscreen python3 summit_test.py --headless")
        elif best_method == "纯Python":
            print("python3 summit_test_pure.py --steps 20000")

    else:
        print("\n❌ 未找到可行的运行方法")
        print("请尝试:")
        print("1. 运行: bash install_swrast.sh")
        print("2. 检查WSL和VcXsrv配置")
        print("3. 考虑使用原生Linux环境")

if __name__ == "__main__":
    main()
