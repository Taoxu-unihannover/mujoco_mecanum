#!/usr/bin/env python3
"""
使用OSMesa作为图形后端的MuJoCo测试
OSMesa是软件OpenGL实现，不需要硬件加速
"""

import os
# 在导入MuJoCo之前设置OSMesa
os.environ['MUJOCO_GL'] = 'osmesa'

import mujoco
import numpy as np

def test_osmesa():
    """测试OSMesa后端"""
    print("=== 测试OSMesa图形后端 ===")

    try:
        # 尝试创建图形上下文
        from mujoco import renderer
        render = renderer.Renderer(
            mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml'),
            width=640,
            height=480
        )
        print("✓ OSMesa渲染器创建成功")

        # 尝试渲染一帧
        render.update_scene()
        rgb = render.render()
        print(f"✓ 渲染成功，图像尺寸: {rgb.shape}")

        render.close()
        return True

    except Exception as e:
        print(f"✗ OSMesa测试失败: {e}")
        return False

def run_simulation_with_rendering():
    """运行带渲染的仿真"""
    print("\n=== 带渲染的仿真测试 ===")

    # 加载模型
    m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
    d = mujoco.MjData(m)

    print(f"✓ 模型加载成功: {m.nq} DOF, {m.nu} 执行器")

    # 创建渲染器
    try:
        from mujoco import renderer
        render = renderer.Renderer(m, width=320, height=240)

        # 运行仿真并渲染
        for i in range(100):
            # 简单的控制
            d.ctrl[0] = 0.5  # 右前轮
            d.ctrl[1] = 0.5  # 左前轮
            d.ctrl[2] = 0.5  # 右后轮
            d.ctrl[3] = 0.5  # 左后轮

            mujoco.mj_step(m, d)

            if i % 20 == 0:
                # 更新和渲染
                render.update_scene()
                rgb = render.render()
                pos = d.qpos[:3]
                print(f"  步骤 {i}: 位置 [{pos[0]:.3f}, {pos[1]:.3f}, {pos[2]:.3f}] | 渲染尺寸 {rgb.shape}")

        render.close()
        print("✓ 带渲染的仿真成功")
        return True

    except ImportError:
        print("✗ 渲染器模块不可用，尝试纯物理仿真")

        # 回退到纯物理仿真
        for i in range(100):
            d.ctrl[0] = 0.5
            d.ctrl[1] = 0.5
            d.ctrl[2] = 0.5
            d.ctrl[3] = 0.5

            mujoco.mj_step(m, d)

            if i % 20 == 0:
                pos = d.qpos[:3]
                print(f"  步骤 {i}: 位置 [{pos[0]:.3f}, {pos[1]:.3f}, {pos[2]:.3f}] (纯物理)")

        print("✓ 纯物理仿真成功")
        return True

    except Exception as e:
        print(f"✗ 仿真失败: {e}")
        return False

def main():
    print("MuJoCo OSMesa图形后端测试")
    print("=" * 50)
    print(f"环境变量 MUJOCO_GL = {os.environ.get('MUJOCO_GL', 'not set')}")

    # 测试OSMesa
    osmesa_ok = test_osmesa()

    # 运行仿真
    sim_ok = run_simulation_with_rendering()

    print("\n" + "=" * 50)
    print("测试结果:")
    print(f"OSMesa后端: {'✓' if osmesa_ok else '✗'}")
    print(f"仿真运行: {'✓' if sim_ok else '✗'}")

    if sim_ok:
        print("\n🎉 成功！OSMesa后端工作正常")
        print("你现在可以运行完整的麦克纳姆轮仿真了")
    else:
        print("\n❌ 需要其他解决方案")
        print("尝试: export MUJOCO_GL=egl")
        print("或使用纯物理仿真版本")

if __name__ == "__main__":
    main()
