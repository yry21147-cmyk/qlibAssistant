import sys
import os

# 添加本地 qlib 包路径
sys.path.insert(0, os.path.abspath('../'))

# 设置 mlruns 路径
os.environ['MLFLOW_TRACKING_URI'] = 'file:/root/autodl-fs/qlibAssistant/mlruns'
print(f"MLFLOW_TRACKING_URI: {os.environ.get('MLFLOW_TRACKING_URI')}")

# 检查 mlruns 目录是否存在
mlruns_dir = "/root/autodl-fs/qlibAssistant/mlruns"
print(f"mlruns 目录存在: {os.path.exists(mlruns_dir)}")
if os.path.exists(mlruns_dir):
    print(f"mlruns 目录内容: {os.listdir(mlruns_dir)}")

# 导入 QLib 并初始化
import qlib
from qlib.constant import REG_CN
from qlib.workflow import R

# 初始化 QLib
provider_uri = "/root/autodl-fs/qlibAssistant/qlib_data/cn_data/"
qlib.init(provider_uri=provider_uri, region=REG_CN)

# 列出所有实验
try:
    experiments = R.list_experiments()
    print(f"\n实验列表: {experiments}")
    print(f"实验类型: {type(experiments)}")
    
    # 处理不同类型的返回值
    if isinstance(experiments, dict):
        exp_names = list(experiments.keys())
    elif hasattr(experiments, '__iter__'):
        exp_names = list(experiments)
    else:
        exp_names = []
    
    print(f"实验名称列表: {exp_names}")
    
except Exception as e:
    print(f"错误: {e}")
