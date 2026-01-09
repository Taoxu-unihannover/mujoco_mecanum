#!/usr/bin/env python3
"""
测试MuJoCo是否在WSL中正常工作
"""

import os
import sys

def test_basic_mujoco():
    """测试基本MuJoCo功能"""
    print("=== 测试基本MuJoCo功能 ===")

    try:
        import mujoco
        print(f"✓ MuJoCo版本: {mujoco.__version__}")

        # 加载模型
        m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        d = mujoco.MjData(m)
        print("✓ 模型加载成功")
        print(f"  - {m.nq} 个自由度")
        print(f"  - {m.nu} 个执行器")

        # 运行几个步骤
        for i in range(100):
            mujoco.mj_step(m, d)

        print("✓ 物理仿真运行成功")
        return True

    except Exception as e:
        print(f"✗ 基本测试失败: {e}")
        return False

def test_headless_mode():
    """测试headless模式"""
    print("\n=== 测试Headless模式 ===")

    # 设置环境变量
    os.environ['MUJOCO_GL'] = 'offscreen'

    try:
        import mujoco
        m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        d = mujoco.MjData(m)

        # 运行PID控制循环
        mobile_kv = 200.0
        mobile_dot = [0.0] * 4
        target_vel = [1.0, 1.0, 1.0, 1.0]  # 全轮前进

        for step in range(100):
            # 获取当前轮子速度
            mobile_dot[0] = d.qvel[19]  # front_left
            mobile_dot[1] = d.qvel[6]   # front_right
            mobile_dot[2] = d.qvel[45]  # rear_left
            mobile_dot[3] = d.qvel[32]  # rear_right

            # PID控制
            command = [(tv - cv) * mobile_kv for tv, cv in zip(target_vel, mobile_dot)]

            # 应用控制
            d.ctrl[0] = command[1]  # front_right
            d.ctrl[1] = command[0]  # front_left
            d.ctrl[2] = command[3]  # rear_right
            d.ctrl[3] = command[2]  # rear_left

            # 仿真一步
            mujoco.mj_step(m, d)

            if step % 20 == 0:
                print(".3f")

        print("✓ Headless模式测试成功")
        return True

    except Exception as e:
        print(f"✗ Headless模式失败: {e}")
        return False

def test_software_rendering():
    """测试软件渲染模式"""
    print("\n=== 测试软件渲染模式 ===")

    # 设置软件渲染环境
    os.environ['LIBGL_ALWAYS_SOFTWARE'] = '1'
    os.environ['MUJOCO_GL'] = 'offscreen'
    os.environ['__GLX_VENDOR_LIBRARY_NAME'] = 'mesa'

    try:
        import mujoco
        m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        d = mujoco.MjData(m)

        # 简单测试
        for _ in range(50):
            mujoco.mj_step(m, d)

        print("✓ 软件渲染模式测试成功")
        return True

    except Exception as e:
        print(f"✗ 软件渲染模式失败: {e}")
        return False

def main():
    print("MuJoCo WSL功能测试")
    print("=" * 50)

    # 测试各个功能
    basic_ok = test_basic_mujoco()
    headless_ok = test_headless_mode()
    software_ok = test_software_rendering()

    # 总结
    print("\n" + "=" * 50)
    print("测试结果总结:")
    print(f"基本功能: {'✓' if basic_ok else '✗'}")
    print(f"Headless模式: {'✓' if headless_ok else '✗'}")
    print(f"软件渲染: {'✓' if software_ok else '✗'}")

    if basic_ok:
        print("\n🎉 MuJoCo基本功能正常！")

        if headless_ok or software_ok:
            print("✅ 可以运行机器人仿真")
            print("\n推荐命令:")
            if headless_ok:
                print("  python3 summit_test.py --headless")
            if software_ok:
                print("  LIBGL_ALWAYS_SOFTWARE=1 python3 summit_test.py --headless")
        else:
            print("⚠️  图形模式有问题，建议使用纯Python版本:")
            print("  python3 summit_test_pure.py")
    else:
        print("\n❌ MuJoCo存在问题，需要进一步诊断")

if __name__ == "__main__":
    main()
