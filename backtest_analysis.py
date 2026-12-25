import sys
import os
import pickle

# 配置参数
provider_uri = "/root/autodl-fs/qlibAssistant/qlib_data/cn_data/"
benchmark = "SH000300"

# 导入 QLib 相关模块
import qlib
from qlib.constant import REG_CN
from qlib.utils import init_instance_by_config, flatten_dict
from qlib.workflow import R
from qlib.workflow.record_temp import SignalRecord, PortAnaRecord, SigAnaRecord
from qlib.contrib.report import analysis_model, analysis_position
import pandas as pd
import matplotlib.pyplot as plt

# 设置Matplotlib支持中文
plt.rcParams['font.sans-serif'] = ['DejaVu Sans']  # 使用DejaVu Sans字体，它支持中文字符
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# 初始化 QLib
qlib.init(provider_uri=provider_uri, region=REG_CN)

# 导入模型和数据集配置
from roll.myconfig import get_my_config

# 找到训练好的 Transformer 模型的实验
experiments = R.list_experiments()
print(f"实验列表: {experiments}")
print(f"实验类型: {type(experiments)}")

# 确保 experiments 是可迭代的
if isinstance(experiments, dict):
    exp_names = list(experiments.keys())
elif hasattr(experiments, '__iter__'):
    exp_names = list(experiments)
else:
    exp_names = []

# 找到包含 Transformer 模型的实验
transformer_exp = None
for exp_name in exp_names:
    if "Transformer" in exp_name:
        transformer_exp = exp_name
        break

if not transformer_exp:
    raise ValueError("没有找到 Transformer 模型实验")

print(f"找到训练好的模型实验: {transformer_exp}")
exp = R.get_exp(experiment_name=transformer_exp)
recorders = exp.list_recorders()
print(f"记录器数量: {len(recorders)}")

if not recorders or len(recorders) == 0:
    raise ValueError("没有找到训练好的模型记录")

# MLflow 默认按 start_time 降序排序，第一个记录器就是最新的
recorder_ids = list(recorders.keys())
latest_rid = recorder_ids[0]
recorder = exp.get_recorder(recorder_id=latest_rid)

# 从记录器中读取模型、数据集和股票池信息
task_file = recorder.load_object("task")
model_name = task_file["model"]["class"]
dataset_name = task_file["dataset"]["kwargs"]["handler"]["class"]
stock_pool = task_file["dataset"]["kwargs"]["handler"]["kwargs"]["instruments"]

print(f"模型名称: {model_name}")
print(f"数据集名称: {dataset_name}")
print(f"股票池: {stock_pool}")

# 从记录器中读取数据切分信息
segments = task_file["dataset"]["kwargs"]["segments"]
test_segment = segments["test"]
backtest_start = str(test_segment[0].date())
backtest_end = str(test_segment[1].date())
print(f"从训练配置中读取的回测时间段: {backtest_start} 到 {backtest_end}")

# 加载训练好的模型
model = recorder.load_object("params.pkl")
print(f"成功加载模型: {model}")

# 直接使用训练时的数据集配置
dataset = init_instance_by_config(task_file["dataset"])
print(f"成功加载数据集: {dataset}")

# 回测配置
port_analysis_config = {
    "executor": {
        "class": "SimulatorExecutor",
        "module_path": "qlib.backtest.executor",
        "kwargs": {
            "time_per_step": "day",
            "generate_portfolio_metrics": True,
        },
    },
    "strategy": {
        "class": "TopkDropoutStrategy",
        "module_path": "qlib.contrib.strategy",
        "kwargs": {
            "signal": (model, dataset),
            "topk": 50,
            "n_drop": 5,
        },
    },
    "backtest": {
        "start_time": backtest_start,
        "end_time": backtest_end,
        "account": 100000000,
        "benchmark": benchmark,
        "exchange_kwargs": {
            "freq": "day",
            "limit_threshold": 0.095,
            "deal_price": "close",
            "open_cost": 0.0005,
            "close_cost": 0.0015,
            "min_cost": 5,
        },
    },
}

# 启动回测实验
experiment_name = f"backtest_{model_name}_{dataset_name}_{stock_pool}"
with R.start(experiment_name=experiment_name):
    # 保存参数
    R.log_params(model=model_name, dataset=dataset_name, stock_pool=stock_pool)
    
    # 生成信号记录
    recorder = R.get_recorder()
    ba_rid = recorder.id
    sr = SignalRecord(model, dataset, recorder)
    sr.generate()
    
    # 信号分析
    sar = SigAnaRecord(recorder)
    sar.generate()
    
    # 回测分析
    par = PortAnaRecord(recorder, port_analysis_config, "day")
    par.generate()

# 加载回测结果
recorder = R.get_recorder(recorder_id=ba_rid, experiment_name=experiment_name)
print(f"回测记录器: {recorder}")

# 加载预测结果
pred_df = recorder.load_object("pred.pkl")
print(f"预测结果形状: {pred_df.shape}")
print(pred_df.head())

# 加载回测报告
report_normal_df = recorder.load_object("portfolio_analysis/report_normal_1day.pkl")
print(f"回测报告形状: {report_normal_df.shape}")
print(report_normal_df.head())

# 加载持仓信息
positions = recorder.load_object("portfolio_analysis/positions_normal_1day.pkl")
print(f"持仓信息类型: {type(positions)}")
if isinstance(positions, dict):
    print(f"持仓信息键数量: {len(positions)}")
    print(f"持仓信息键: {list(positions.keys())[:5]}")  # 显示前5个键
else:
    print(f"持仓信息形状: {positions.shape}")
    print(positions.head())

# 加载风险分析
analysis_df = recorder.load_object("portfolio_analysis/port_analysis_1day.pkl")
print(f"风险分析形状: {analysis_df.shape}")
print(analysis_df.head())

# 可视化回测结果
print("=== 回测结果可视化 ===")
plt.figure(figsize=(12, 8))
analysis_position.report_graph(report_normal_df)
plt.title("回测报告")
plt.show()

# 风险分析图
plt.figure(figsize=(12, 8))
analysis_position.risk_analysis_graph(analysis_df, report_normal_df)
plt.title("风险分析")
plt.show()

# 模型性能分析
print("=== 模型性能分析 ===")
label_df = dataset.prepare("test", col_set="label")
label_df.columns = ["label"]
pred_label = pd.concat([label_df, pred_df], axis=1, sort=True).reindex(label_df.index)

# IC 分析
plt.figure(figsize=(12, 8))
analysis_position.score_ic_graph(pred_label)
plt.title("IC 分析")
plt.show()

# 模型性能图
plt.figure(figsize=(12, 8))
analysis_model.model_performance_graph(pred_label)
plt.title("模型性能")
plt.show()
