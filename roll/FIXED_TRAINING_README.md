# 固定时间段训练配置说明

## 概述
本配置用于不使用滚动训练的场景，使用固定的时间段进行模型训练。

## 时间段配置
- **训练集**：2013-01-01 到 2019-12-31
- **验证集**：2020-01-01 到 2022-12-31
- **测试集**：2023-01-01 到 2026-12-31

## 配置文件
配置文件：`config_transformer_fixed.yaml`

关键配置项：
```yaml
# 不使用滚动训练
rolling_type: none

# 固定时间段配置
train_start: "2013-01-01"
train_end: "2019-12-31"
valid_start: "2020-01-01"
valid_end: "2022-12-31"
test_start: "2023-01-01"
test_end: "2026-12-31"
```

## 代码修改

### 1. myconfig.py
添加了新函数 `get_my_config_with_fixed_segments`，用于创建固定时间段的配置。

### 2. traincli.py
- 修改了 `__init__` 方法，在 `rolling_type` 为 `none` 时不创建 `RollingGen`
- 修改了 `start` 方法，在 `rolling_type` 为 `none` 时调用 `start_fixed` 方法
- 添加了新方法 `start_fixed`，用于执行固定时间段的训练

## 使用方法

### 方法1：使用配置文件
```bash
cd /root/autodl-fs/qlibAssistant/roll
python roll.py --config config_transformer_fixed.yaml train start
```

### 方法2：使用命令行参数
```bash
cd /root/autodl-fs/qlibAssistant/roll
python roll.py \
  --config config_transformer_fixed.yaml \
  --rolling_type none \
  --train_start "2013-01-01" \
  --train_end "2019-12-31" \
  --valid_start "2020-01-01" \
  --valid_end "2022-12-31" \
  --test_start "2023-01-01" \
  --test_end "2026-12-31" \
  train start
```

## 实验结果
- **实验名称**：`p_TransformerModel_Alpha158_csi300_fixed_transformer_fixed_{time}`
- **记录器数量**：1个（不使用滚动训练）
- **模型**：TransformerModel
- **数据集**：Alpha158
- **股票池**：csi300

## 注意事项
1. 确保数据路径正确：`/root/autodl-fs/qlibAssistant/qlib_data/cn_data/`
2. 确保数据覆盖时间段：2013-01-01 到 2026-12-31
3. 训练完成后，实验结果保存在 `mlruns` 目录下
4. 一个实验只有一个记录器（run）

## 与滚动训练的区别
| 特性 | 滚动训练 | 固定时间段训练 |
|------|---------|---------------|
| rolling_type | expanding/sliding | none |
| 记录器数量 | 多个（每个滚动窗口一个） | 1个 |
| 时间段 | 自动生成滚动窗口 | 固定配置 |
| 实验名称 | 包含step信息 | 包含fixed标识 |
