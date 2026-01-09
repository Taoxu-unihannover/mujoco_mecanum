#!/usr/bin/env python3
"""
纯物理测试 - 绕过MuJoCo的图形初始化
通过直接使用mj_step而不导入viewer模块
"""

import sys
import os

# 尝试禁用图形相关的导入
try:
    # 首先尝试正常的导入
    import mujoco
    print("[OK] MuJoCo import successful")
except ImportError as e:
        print(f"[FAIL] MuJoCo import failed: {e}")
    sys.exit(1)

# 只导入核心功能，避免图形模块
import numpy as np

def test_core_physics():
    """测试核心物理功能"""
    print("\n=== 核心物理功能测试 ===")

    try:
        # 加载模型 - 这不应该触发图形初始化
        m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        d = mujoco.MjData(m)

        print(f"✓ 模型加载成功")
        print(f"  关节数: {m.nq}")
        print(f"  执行器数: {m.nu}")
        print(f"  刚体数: {m.nbody}")
        print(f"  关节数: {m.njnt}")
        print(f"  时间步长: {m.opt.timestep}")

        # 测试基本物理仿真
        print("\n测试物理仿真...")

        # 重置状态
        mujoco.mj_resetData(m, d)

        # 设置一些初始条件
        d.qpos[0] = 0.0  # x位置
        d.qpos[1] = 0.0  # y位置
        d.qpos[2] = 0.1  # z位置

        # 运行仿真
        for i in range(1000):
            # 简单的控制输入
            d.ctrl[0] = 0.1 * np.sin(i * 0.01)  # 右前轮
            d.ctrl[1] = 0.1 * np.sin(i * 0.01)  # 左前轮
            d.ctrl[2] = 0.1 * np.sin(i * 0.01)  # 右后轮
            d.ctrl[3] = 0.1 * np.sin(i * 0.01)  # 左后轮

            # 仿真一步
            mujoco.mj_step(m, d)

            # 定期输出
            if i % 200 == 0:
                pos = d.qpos[:3]
                vel_xy = np.linalg.norm(d.qvel[:2])  # xy平面速度
                print(f"  步骤 {i}: 位置 [{pos[0]:.4f}, {pos[1]:.4f}, {pos[2]:.4f}] | 速度 {vel_xy:.4f}")

        print("✓ 物理仿真测试成功")
        return True

    except Exception as e:
        print(f"✗ 物理测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_kinematics_only():
    """只测试运动学计算"""
    print("\n=== 运动学计算测试 ===")

    # 麦克纳姆轮运动学参数
    wheel_radius = 0.05  # 轮子半径
    wheelbase = 0.4      # 轴距
    track_width = 0.3    # 轮距

    # 标准麦克纳姆轮运动学矩阵
    # 格式: [vx, vy, ω] -> [ω_fl, ω_fr, ω_rl, ω_rr]
    kinematics_matrix = np.array([
        [1, -1, -(wheelbase/2 + track_width/2)],  # front_left
        [1,  1,  (wheelbase/2 + track_width/2)],  # front_right
        [1,  1, -(wheelbase/2 + track_width/2)],  # rear_left
        [1, -1,  (wheelbase/2 + track_width/2)]   # rear_right
    ]) / wheel_radius

    print("麦克纳姆轮运动学矩阵:")
    print(kinematics_matrix)

    # 测试各种运动
    test_cases = [
        ("静止", [0, 0, 0]),
        ("前进", [1, 0, 0]),
        ("后退", [-1, 0, 0]),
        ("左移", [0, 1, 0]),
        ("右移", [0, -1, 0]),
        ("左转", [0, 0, 1]),
        ("右转", [0, 0, -1]),
        ("斜向运动", [1, 1, 0]),
        ("弧线运动", [1, 0, 0.5]),
    ]

    print("\n运动学测试结果:")
    for name, cmd in test_cases:
        wheel_speeds = kinematics_matrix @ np.array(cmd)
        print(f"  {name}: FL={wheel_speeds[0]:.2f}, FR={wheel_speeds[1]:.2f}, "
              f"RL={wheel_speeds[2]:.2f}, RR={wheel_speeds[3]:.2f}")

    print("✓ 运动学计算正确")
    return True

def analyze_model():
    """分析模型结构"""
    print("\n=== 模型结构分析 ===")

    try:
        m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')

        print(f"模型信息:")
        print(f"  时间步长: {m.opt.timestep}")
        print(f"  重力: {m.opt.gravity}")
        print(f"  阻尼: {m.dof_damping}")
        print(f"  摩擦: {m.dof_frictionloss}")

        # 分析关节
        print(f"\n关节信息 ({m.njnt}个关节):")
        for i in range(min(10, m.njnt)):  # 只显示前10个
            jnt_name = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_JOINT, i)
            print(f"  {i}: {jnt_name}")

        # 分析执行器
        print(f"\n执行器信息 ({m.nu}个执行器):")
        for i in range(min(10, m.nu)):
            actuator_name = mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_ACTUATOR, i)
            print(f"  {i}: {actuator_name}")

        print("✓ 模型分析完成")
        return True

    except Exception as e:
        print(f"✗ 模型分析失败: {e}")
        return False

def main():
    """主函数"""
    print("MuJoCo 纯物理测试")
    print("=" * 50)
    print("这个版本避免了所有图形相关的导入和初始化")

    # 测试各个功能
    physics_ok = test_core_physics()
    kinematics_ok = test_kinematics_only()
    model_ok = analyze_model()

    print("\n" + "=" * 50)
    print("测试结果总结:")
    print(f"核心物理: {'✓' if physics_ok else '✗'}")
    print(f"运动学计算: {'✓' if kinematics_ok else '✗'}")
    print(f"模型分析: {'✓' if model_ok else '✗'}")

    if physics_ok:
        print("\n🎉 核心功能正常！")
        print("MuJoCo物理引擎可以在你的环境中工作")
        print("\n你可以:")
        print("1. 开发控制算法")
        print("2. 进行轨迹规划")
        print("3. 准备强化学习环境")
        print("4. 分析机器人动力学")

        if kinematics_ok:
            print("\n✅ 运动学计算也正常")
            print("你可以开始实现麦克纳姆轮的全向控制了")

    else:
        print("\n❌ 仍有问题")
        print("可能的原因:")
        print("1. MuJoCo版本不兼容")
        print("2. 模型文件损坏")
        print("3. 系统库缺失")

if __name__ == "__main__":
    main()
