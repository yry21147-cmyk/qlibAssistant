# 预处理对比实验方案

## 实验目的
比较使用和不使用预处理处理器对模型性能的影响，验证预处理对特征鲁棒性和模型效果的提升。

## 实验配置

### 1. 不使用预处理的配置 (`config_no_preprocess.yaml`)
- 模型：Linear
- 数据集：Alpha158
- 股票池：csi300
- 滚动类型：expanding
- 处理器：无

### 2. 使用预处理的配置 (`config_with_preprocess.yaml`)
- 模型：Linear
- 数据集：Alpha158
- 股票池：csi300
- 滚动类型：expanding
- 处理器：
  - `RobustZScoreNorm`：对特征进行稳健的 Z-Score 标准化，裁剪异常值
  - `Fillna`：填充特征中的缺失值
  - `CSRankNorm`：对标签进行排序标准化

## 运行步骤

### 1. 运行不使用预处理的实验
```bash
cd /root/autodl-fs/qlibAssistant/roll && python ./roll.py train start --config_path ./config_no_preprocess.yaml
```

### 2. 运行使用预处理的实验
```bash
cd /root/autodl-fs/qlibAssistant/roll && python ./roll.py train start --config_path ./config_with_preprocess.yaml
```

## 结果分析

### 1. 模型性能指标
运行以下命令查看模型性能：
```bash
cd /root/autodl-fs/qlibAssistant/roll && python ./roll.py model list
```

### 2. 关键指标对比
- **IC (Information Coefficient)**：衡量预测值与真实值之间的相关性
- **ICIR (Information Coefficient Information Ratio)**：IC 的稳定性
- **RankIC**：排序预测值与真实值之间的相关性
- **RankICIR**：RankIC 的稳定性
- **Sharpe Ratio**：夏普比率，衡量风险调整后的收益
- **Max Drawdown**：最大回撤，衡量风险

### 3. 预期结果
使用预处理的模型预期会表现更好，因为：
- `RobustZScoreNorm` 可以减少异常值的影响，提高特征鲁棒性
- `Fillna` 可以处理缺失值，提高数据完整性
- `CSRankNorm` 可以优化标签分布，提高模型对排序任务的性能

## 注意事项
- 确保数据已正确下载（运行 `python ./roll.py data update`）
- 实验可能需要较长时间运行，具体取决于数据量和计算资源
- 可以通过修改 `step` 参数调整滚动窗口大小，影响实验运行时间

## 结论
通过对比实验，我们可以验证预处理处理器对模型性能的影响，为后续模型调优提供参考。