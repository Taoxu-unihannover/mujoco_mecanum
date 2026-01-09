#!/usr/bin/env python3
"""
修复WSL中MuJoCo GLFW问题的脚本
"""

import os
import sys

def fix_gl_environment():
    """设置OpenGL环境变量"""
    print("=== 修复OpenGL环境变量 ===")

    # 设置环境变量
    env_vars = {
        'LIBGL_ALWAYS_SOFTWARE': '0',  # 优先使用硬件加速
        '__GLX_VENDOR_LIBRARY_NAME': 'mesa',  # 指定Mesa驱动
        'MESA_GL_VERSION_OVERRIDE': '3.3',  # 覆盖GL版本
        'MESA_GLSL_VERSION_OVERRIDE': '330',  # 覆盖GLSL版本
    }

    for var, value in env_vars.items():
        os.environ[var] = value
        print(f"设置 {var}={value}")

    print("✓ 环境变量设置完成")

def test_basic_opengl():
    """测试基本OpenGL功能"""
    print("\n=== 测试基本OpenGL ===")
    try:
        import OpenGL.GL as gl
        import OpenGL.GLUT as glut

        # 尝试创建上下文
        glut.glutInit([])
        glut.glutInitDisplayMode(glut.GLUT_DOUBLE | glut.GLUT_RGB)
        glut.glutInitWindowSize(400, 400)
        glut.glutCreateWindow(b"Test Window")

        # 测试基本GL功能
        version = gl.glGetString(gl.GL_VERSION)
        print(f"✓ OpenGL版本: {version}")

        glut.glutDestroyWindow(glut.glutGetWindow())
        return True

    except Exception as e:
        print(f"✗ OpenGL测试失败: {e}")
        return False

def test_mujoco_minimal():
    """测试最小化的MuJoCo功能"""
    print("\n=== 测试最小化MuJoCo ===")
    try:
        import mujoco

        # 加载模型
        m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        d = mujoco.MjData(m)

        # 运行几个步骤
        for _ in range(10):
            mujoco.mj_step(m, d)

        print("✓ MuJoCo最小化测试成功")
        return True

    except Exception as e:
        print(f"✗ MuJoCo测试失败: {e}")
        return False

def test_mujoco_viewer():
    """测试MuJoCo查看器（多种方法）"""
    print("\n=== 测试MuJoCo查看器 ===")

    # 方法1: 尝试标准查看器
    try:
        import mujoco
        import mujoco.viewer

        print("尝试标准查看器...")

        # 禁用一些可能有问题的选项
        os.environ['MUJOCO_GL'] = 'egl'  # 尝试EGL后端

        m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
        d = mujoco.MjData(m)

        with mujoco.viewer.launch_passive(m, d) as viewer:
            print("✓ 标准查看器成功启动")
            import time
            time.sleep(0.1)  # 短暂运行
            viewer.close()
        return True

    except Exception as e:
        print(f"✗ 标准查看器失败: {e}")

        # 方法2: 尝试offscreen渲染
        try:
            print("尝试offscreen渲染...")
            os.environ['MUJOCO_GL'] = 'offscreen'

            m = mujoco.MjModel.from_xml_path('robots/summit_xl_description/summit_xls.xml')
            d = mujoco.MjData(m)

            with mujoco.viewer.launch_passive(m, d) as viewer:
                print("✓ Offscreen查看器成功启动")
                viewer.close()
            return True

        except Exception as e2:
            print(f"✗ Offscreen查看器也失败: {e2}")

    return False

def main():
    print("WSL MuJoCo图形修复工具")
    print("=" * 50)

    # 修复环境
    fix_gl_environment()

    # 测试组件
    gl_ok = test_basic_opengl()
    mujoco_ok = test_mujoco_minimal()
    viewer_ok = test_mujoco_viewer()

    # 总结
    print("\n" + "=" * 50)
    print("修复结果总结:")
    print(f"基本OpenGL: {'✓' if gl_ok else '✗'}")
    print(f"MuJoCo核心: {'✓' if mujoco_ok else '✗'}")
    print(f"图形查看器: {'✓' if viewer_ok else '✗'}")

    if viewer_ok:
        print("\n✅ 所有测试通过！现在可以运行:")
        print("   python3 summit_test.py")
    else:
        print("\n⚠️  图形查看器仍有问题，建议:")
        print("   1. 使用headless模式: python3 summit_test.py --headless")
        print("   2. 使用纯Python版本: python3 summit_test_pure.py")
        print("   3. 检查VcXsrv配置")

        # 提供更多故障排除建议
        print("\n🔧 高级故障排除:")
        print("   • 尝试不同的GL后端:")
        print("     export MUJOCO_GL=egl")
        print("     export MUJOCO_GL=offscreen")
        print("   • 检查GLFW版本兼容性")
        print("   • 尝试更新Mesa驱动")

if __name__ == "__main__":
    main()
