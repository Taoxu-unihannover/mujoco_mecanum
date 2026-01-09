#!/usr/bin/env python3
"""
简化版MuJoCo测试 - 不使用任何图形功能
"""

def test_pure_mujoco():
    """只测试MuJoCo物理引擎，不涉及图形"""
    print("=== 测试纯MuJoCo物理引擎 ===")

    try:
        import mujoco
        print(f"✓ MuJoCo版本: {mujoco.__version__}")

        # 加载模型
        m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        d = mujoco.MjData(m)

        print("✓ 模型加载成功"        print(f"  - {m.nq} 个自由度 (DOF)")
        print(f"  - {m.nu} 个执行器 (actuators)")
        print(f"  - {m.nbody} 个刚体 (bodies)")
        print(f"  - {m.njnt} 个关节 (joints)")

        # 测试物理仿真
        print("\n测试物理仿真...")
        for i in range(1000):
            mujoco.mj_step(m, d)
            if i % 200 == 0:
                print(f"  步骤 {i}: 位置 [{d.qpos[0]:.3f}, {d.qpos[1]:.3f}, {d.qpos[2]:.3f}]")

        print("✓ 物理仿真运行成功")
        return True

    except Exception as e:
        print(f"✗ 物理引擎测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_control():
    """测试控制系统"""
    print("\n=== 测试控制系统 ===")

    try:
        import mujoco
        m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        d = mujoco.MjData(m)

        # 设置一些控制输入
        d.ctrl[0] = 1.0  # 右前轮
        d.ctrl[1] = 1.0  # 左前轮
        d.ctrl[2] = 1.0  # 右后轮
        d.ctrl[3] = 1.0  # 左后轮

        print("设置控制输入: 前进模式")

        # 运行几个步骤观察效果
        for i in range(500):
            mujoco.mj_step(m, d)
            if i % 100 == 0:
                # 获取轮子速度
                wheel_speeds = [
                    d.qvel[19],  # front_left
                    d.qvel[6],   # front_right
                    d.qvel[45],  # rear_left
                    d.qvel[32],  # rear_right
                ]
                print(f"  步骤 {i}: 轮子速度 {wheel_speeds}")

        print("✓ 控制系统测试成功")
        return True

    except Exception as e:
        print(f"✗ 控制系统测试失败: {e}")
        return False

def main():
    print("简化版MuJoCo测试 (无图形)")
    print("=" * 40)

    # 测试纯物理引擎
    physics_ok = test_pure_mujoco()
    control_ok = test_control()

    # 总结
    print("\n" + "=" * 40)
    print("测试结果:")
    print(f"物理引擎: {'✓' if physics_ok else '✗'}")
    print(f"控制系统: {'✓' if control_ok else '✗'}")

    if physics_ok:
        print("\n🎉 MuJoCo物理引擎工作正常！")
        print("这意味着你可以进行机器人仿真和控制开发。")
        print("\n建议下一步:")
        print("1. 使用纯Python版本: python3 summit_test_pure.py")
        print("2. 或开发自己的控制算法")
    else:
        print("\n❌ 基本功能仍有问题，可能需要:")
        print("1. 检查MuJoCo安装: pip list | grep mujoco")
        print("2. 验证模型文件是否存在")
        print("3. 检查Python环境")

if __name__ == "__main__":
    main()
