#!/bin/bash

# 重新安装 PyTorch 2.4.1+cu118
echo "正在重新安装 PyTorch 2.4.1+cu118..."

# 卸载现有 PyTorch
pip uninstall -y torch torchvision torchaudio

# 安装 PyTorch 2.4.1+cu118
pip install torch==2.4.1 torchvision==0.19.1 torchaudio==2.4.1 --index-url https://download.pytorch.org/whl/cu118

echo "验证安装结果..."
python -c "import torch; print('PyTorch version:', torch.__version__); print('CUDA version:', torch.version.cuda); print('CUDA available:', torch.cuda.is_available())"

echo "安装完成！"
echo ""
echo "注意：PyTorch 2.4.1+cu118 不支持 RTX 5090 的 sm_120 架构"
echo "如果要使用 GPU，需要修改代码强制使用 CPU 或升级到支持 sm_120 的 PyTorch 版本"


