#!/usr/bin/env python3
"""
纯物理仿真 - 不涉及任何图形渲染
基于MuJoCo物理引擎的麦克纳姆轮控制仿真
"""

import mujoco
import numpy as np
import time

def run_mecanum_simulation():
    """运行麦克纳姆轮仿真"""
    print("=== 麦克纳姆轮物理仿真 ===")
    print("加载SUMMIT-XL模型...")

    # 加载模型
    m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
    d = mujoco.MjData(m)

    print(f"✓ 模型加载成功: {m.nq} DOF, {m.nu} 执行器")

    # 仿真参数
    duration = 10.0  # 仿真时长(秒)
    dt = m.opt.timestep
    steps = int(duration / dt)

    # PID控制参数
    kp = 200.0  # 比例增益

    # 运动阶段定义
    phases = [
        {"name": "停止", "duration": 1.0, "velocities": [0, 0, 0, 0]},
        {"name": "前进", "duration": 2.0, "velocities": [1, 1, 1, 1]},
        {"name": "左转", "duration": 2.0, "velocities": [1, -1, 1, -1]},
        {"name": "右转", "duration": 2.0, "velocities": [-1, 1, -1, 1]},
        {"name": "斜向移动", "duration": 2.0, "velocities": [1, 0, 0, 1]},
        {"name": "原地旋转", "duration": 1.0, "velocities": [1, -1, -1, 1]},
    ]

    # 计算每个阶段的步数
    for phase in phases:
        phase["steps"] = int(phase["duration"] / dt)

    print(f"\n开始仿真: {steps} 步, 持续 {duration} 秒")
    print("运动阶段:")
    for i, phase in enumerate(phases):
        print(f"  {i+1}. {phase['name']}: {phase['duration']}秒")

    # 数据记录
    sim_data = {
        "time": [],
        "position": [],
        "target_vel": [],
        "actual_vel": [],
        "control": []
    }

    # 主仿真循环
    current_phase = 0
    phase_step = 0
    start_time = time.time()

    for step in range(steps):
        # 获取当前阶段
        phase = phases[current_phase]

        # PID控制
        target_vel = np.array(phase["velocities"])

        # 获取当前轮子速度
        actual_vel = np.array([
            d.qvel[19],  # front_left
            d.qvel[6],   # front_right
            d.qvel[45],  # rear_left
            d.qvel[32],  # rear_right
        ])

        # 计算控制输入 (简单P控制)
        control = kp * (target_vel - actual_vel)

        # 应用控制 (注意轮子顺序)
        d.ctrl[0] = control[1]  # front_right
        d.ctrl[1] = control[0]  # front_left
        d.ctrl[2] = control[3]  # rear_right
        d.ctrl[3] = control[2]  # rear_left

        # 仿真一步
        mujoco.mj_step(m, d)

        # 记录数据
        sim_data["time"].append(step * dt)
        sim_data["position"].append([d.qpos[0], d.qpos[1], d.qpos[2]])
        sim_data["target_vel"].append(target_vel.copy())
        sim_data["actual_vel"].append(actual_vel.copy())
        sim_data["control"].append(control.copy())

        # 阶段切换
        phase_step += 1
        if phase_step >= phase["steps"]:
            current_phase = (current_phase + 1) % len(phases)
            phase_step = 0

        # 定期输出状态
        if step % 500 == 0:
            elapsed = time.time() - start_time
            progress = (step + 1) / steps * 100
            pos = d.qpos[:3]
            print("2.1f"
                  f"阶段: {phase['name']} | "
                  f"位置: [{pos[0]:.2f}, {pos[1]:.2f}, {pos[2]:.2f}] | "
                  f"速度: {actual_vel}")

    # 仿真完成
    total_time = time.time() - start_time
    final_pos = d.qpos[:3]

    print("=== 仿真完成 ===")
    print(f"总时间: {total_time:.2f} 秒")
    print(f"步/秒: {steps/total_time:.3f}")
    print(f"最终位置: [{final_pos[0]:.3f}, {final_pos[1]:.3f}, {final_pos[2]:.3f}]")

    # 保存数据
    save_simulation_data(sim_data)

    return sim_data

def save_simulation_data(data):
    """保存仿真数据到CSV"""
    print("\n保存仿真数据...")

    try:
        import pandas as pd

        # 整理数据
        df_data = {
            'time': data['time'],
            'pos_x': [p[0] for p in data['position']],
            'pos_y': [p[1] for p in data['position']],
            'pos_z': [p[2] for p in data['position']],
            'target_fl': [v[0] for v in data['target_vel']],
            'target_fr': [v[1] for v in data['target_vel']],
            'target_rl': [v[2] for v in data['target_vel']],
            'target_rr': [v[3] for v in data['target_vel']],
            'actual_fl': [v[0] for v in data['actual_vel']],
            'actual_fr': [v[1] for v in data['actual_vel']],
            'actual_rl': [v[2] for v in data['actual_vel']],
            'actual_rr': [v[3] for v in data['actual_vel']],
            'control_fl': [c[0] for c in data['control']],
            'control_fr': [c[1] for c in data['control']],
            'control_rl': [c[2] for c in data['control']],
            'control_rr': [c[3] for c in data['control']],
        }

        df = pd.DataFrame(df_data)
        filename = f"mecanum_simulation_{int(time.time())}.csv"
        df.to_csv(filename, index=False)
        print(f"✓ 数据保存到: {filename}")

    except ImportError:
        print("⚠️  pandas未安装，跳过数据保存")
        # 简单文本保存
        with open("simulation_log.txt", "w") as f:
            f.write("time,pos_x,pos_y,pos_z,target_vel,actual_vel,control\n")
            for i in range(len(data['time'])):
                if i % 100 == 0:  # 只保存部分数据
                    pos = data['position'][i]
                    vel = data['actual_vel'][i]
                    ctrl = data['control'][i]
                    f.write(".3f"
                           f"{pos[0]:.3f},{pos[1]:.3f},{pos[2]:.3f},"
                           f"{vel[0]:.3f},{vel[1]:.3f},{vel[2]:.3f},{vel[3]:.3f},"
                           f"{ctrl[0]:.3f},{ctrl[1]:.3f},{ctrl[2]:.3f},{ctrl[3]:.3f}\n")
        print("✓ 简化数据保存到: simulation_log.txt")

def analyze_performance(data):
    """分析仿真性能"""
    print("\n=== 性能分析 ===")

    # 计算最终位置变化
    start_pos = np.array(data['position'][0][:2])  # x,y
    end_pos = np.array(data['position'][-1][:2])
    distance = np.linalg.norm(end_pos - start_pos)

    print(f"总移动距离: {distance:.2f} 米")
    # 计算平均控制误差
    errors = []
    for target, actual in zip(data['target_vel'], data['actual_vel']):
        error = np.mean(np.abs(np.array(target) - np.array(actual)))
        errors.append(error)

    avg_error = np.mean(errors)
    print(f"平均控制误差: {avg_error:.3f}")
    # 分析不同运动模式的效果
    print("\n运动轨迹分析:")
    print(f"轨迹点数: {len(data['position'])}")    # 简单的轨迹可视化 (文本形式)
    print("轨迹预览 (每100步一个点):")
    for i in range(0, len(data['position']), 100):
        pos = data['position'][i]
        print(f"  点{i}: ({pos[0]:.1f}, {pos[1]:.1f})")

def main():
    """主函数"""
    print("MuJoCo 麦克纳姆轮物理仿真")
    print("=" * 50)
    print("这个版本完全不使用图形渲染，只测试物理引擎和控制算法")

    try:
        # 运行仿真
        sim_data = run_mecanum_simulation()

        # 分析结果
        analyze_performance(sim_data)

        print("\n" + "=" * 50)
        print("🎉 仿真成功完成！")
        print("\n你可以:")
        print("1. 查看保存的CSV文件分析详细数据")
        print("2. 修改控制参数进行更多实验")
        print("3. 集成到你的机器人控制系统中")

    except Exception as e:
        print(f"\n❌ 仿真失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
