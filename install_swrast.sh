#!/bin/bash
# 安装软件OpenGL渲染器用于WSL

echo "=== 安装软件OpenGL渲染器 ==="

# 更新包列表
sudo apt update

# 安装软件渲染器
echo "安装Mesa软件渲染器..."
sudo apt install -y \
    libgl1-mesa-glx \
    libgl1-mesa-dri \
    libegl1-mesa \
    libgles2-mesa \
    mesa-utils \
    mesa-common-dev \
    libglu1-mesa-dev \
    libosmesa6-dev \
    libgles2-mesa-dev

# 安装开发工具
sudo apt install -y \
    build-essential \
    cmake \
    pkg-config

# 创建符号链接（如果需要）
echo "检查并创建软件渲染器符号链接..."
SWRast_PATH="/usr/lib/x86_64-linux-gnu/dri/swrast_dri.so"

if [ ! -f "$SWRast_PATH" ]; then
    echo "软件渲染器不存在，尝试查找..."
    find /usr -name "*swrast*" 2>/dev/null

    # 尝试创建符号链接
    if [ -f "/usr/lib/dri/swrast_dri.so" ]; then
        sudo ln -sf /usr/lib/dri/swrast_dri.so "$SWRast_PATH"
        echo "创建了符号链接: /usr/lib/dri/swrast_dri.so -> $SWRast_PATH"
    elif [ -f "/usr/lib/x86_64-linux-gnu/dri/swrast_dri.so" ]; then
        echo "软件渲染器已存在于正确位置"
    else
        echo "警告: 找不到软件渲染器文件"
        echo "尝试从源代码编译..."

        # 克隆并编译Mesa (可选)
        cd /tmp
        git clone https://gitlab.freedesktop.org/mesa/mesa.git
        cd mesa
        meson builddir
        cd builddir
        meson configure -Dgallium-drivers=swrast -Dvulkan-drivers= -Dprefix=/usr
        ninja
        sudo ninja install
    fi
else
    echo "软件渲染器已存在: $SWRast_PATH"
fi

# 测试安装
echo ""
echo "=== 测试安装 ==="
glxinfo | grep -E "(OpenGL|direct rendering|renderer)"

echo ""
echo "=== 测试软件渲染 ==="
export LIBGL_ALWAYS_SOFTWARE=1
glxinfo | grep -E "(OpenGL|direct rendering|renderer)"

echo ""
echo "=== 完成 ==="
echo "现在可以尝试运行:"
echo "  export LIBGL_ALWAYS_SOFTWARE=1"
echo "  export MUJOCO_GL=offscreen"
echo "  python3 summit_test.py"
