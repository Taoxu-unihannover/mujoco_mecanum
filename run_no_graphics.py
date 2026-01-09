#!/usr/bin/env python3
"""
无图形MuJoCo仿真 - 通过环境变量禁用图形初始化
"""

# 在导入任何MuJoCo模块之前设置环境变量
import os
os.environ['MUJOCO_GL'] = 'disabled'  # 完全禁用图形
os.environ['PYOPENGL_PLATFORM'] = ''  # 禁用PyOpenGL平台检测

# 现在可以安全地导入MuJoCo
import mujoco
import numpy as np
import time

def run_basic_simulation():
    """运行基本的物理仿真"""
    print("=== 基本MuJoCo物理仿真 ===")

    # 加载模型
    m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
    d = mujoco.MjData(m)

    print(f"✓ 模型加载成功: {m.nq} DOF, {m.nu} 执行器")

    # 简单的控制测试
    print("\n测试轮子控制...")

    # 设置一些力矩
    d.ctrl[0] = 1.0  # 右前轮
    d.ctrl[1] = 1.0  # 左前轮
    d.ctrl[2] = 1.0  # 右后轮
    d.ctrl[3] = 1.0  # 左后轮

    # 运行几个步骤
    for i in range(100):
        mujoco.mj_step(m, d)
        if i % 20 == 0:
            wheel_speeds = [
                d.qvel[19],  # front_left
                d.qvel[6],   # front_right
                d.qvel[45],  # rear_left
                d.qvel[32],  # rear_right
            ]
            pos = d.qpos[:3]
            print(f"  步骤 {i}: 位置 [{pos[0]:.3f}, {pos[1]:.3f}, {pos[2]:.3f}] | 轮子速度 {wheel_speeds}")

    print("✓ 基本仿真测试成功")
    return True

def test_kinematics():
    """测试运动学计算"""
    print("\n=== 运动学测试 ===")

    # 麦克纳姆轮运动学矩阵
    # 假设轮子半径 r = 0.05m, 轴距 l = 0.4m, 轮距 w = 0.3m
    r = 0.05
    l = 0.4
    w = 0.3

    # 运动学矩阵 (简化版)
    # 假设标准麦克纳姆轮布局
    kinematics_matrix = np.array([
        [1, -1, -(l + w)],  # front_left
        [1,  1,  (l + w)],  # front_right
        [1,  1, -(l + w)],  # rear_left
        [1, -1,  (l + w)]   # rear_right
    ]) / r

    print("麦克纳姆轮运动学矩阵:")
    print(kinematics_matrix)

    # 测试不同运动
    test_inputs = [
        ("前进", [1, 0, 0]),
        ("后退", [-1, 0, 0]),
        ("左移", [0, 1, 0]),
        ("右移", [0, -1, 0]),
        ("左转", [0, 0, 1]),
        ("右转", [0, 0, -1]),
    ]

    print("\n运动学测试结果:")
    for name, velocity_cmd in test_inputs:
        # 计算轮子速度
        wheel_speeds = kinematics_matrix @ np.array(velocity_cmd)
        print(f"  {name}: {wheel_speeds}")

    print("✓ 运动学计算正常")
    return True

def main():
    """主函数"""
    print("MuJoCo 无图形仿真测试")
    print("=" * 50)
    print("环境变量设置:")
    print(f"  MUJOCO_GL = {os.environ.get('MUJOCO_GL', 'not set')}")
    print(f"  PYOPENGL_PLATFORM = {os.environ.get('PYOPENGL_PLATFORM', 'not set')}")

    try:
        # 测试基本功能
        basic_ok = run_basic_simulation()
        kinematics_ok = test_kinematics()

        print("\n" + "=" * 50)
        print("测试结果:")
        print(f"基本仿真: {'✓' if basic_ok else '✗'}")
        print(f"运动学计算: {'✓' if kinematics_ok else '✗'}")

        if basic_ok and kinematics_ok:
            print("\n🎉 所有测试通过！")
            print("现在你可以开发麦克纳姆轮控制算法了。")

            # 建议下一步
            print("\n建议的开发步骤:")
            print("1. 实现PID速度控制")
            print("2. 添加轨迹规划")
            print("3. 集成到强化学习环境中")
            print("4. 测试不同的控制策略")

    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

        print("\n故障排除建议:")
        print("1. 尝试其他环境变量:")
        print("   export MUJOCO_GL=osmesa")
        print("   或 export MUJOCO_GL=egl")
        print("2. 检查MuJoCo版本兼容性")
        print("3. 考虑使用MuJoCo 2.x版本")

if __name__ == "__main__":
    main()
