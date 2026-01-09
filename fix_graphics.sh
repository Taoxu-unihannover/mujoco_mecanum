#!/bin/bash

echo "Installing Mesa graphics drivers for MuJoCo in WSL..."

# Update package list
sudo apt update

# Install Mesa graphics drivers
sudo apt install -y libgl1-mesa-glx libgl1-mesa-dri libegl1-mesa libgles2-mesa mesa-utils

# Install additional dependencies that might be needed
sudo apt install -y libglu1-mesa libglu1-mesa-dev

echo "Graphics drivers installed. You can now try running:"
echo "python3 summit_test.py"
echo ""
echo "If you still get graphics errors, try running in headless mode:"
echo "python3 summit_test.py --headless"

