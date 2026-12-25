#!/bin/bash
echo "=============================================="
echo "1. 配置文件中的路径"
echo "=============================================="
cat /root/autodl-fs/qlibAssistant/roll/config.yaml | grep -E "(uri_folder|analysis_folder|provider_uri)"

echo ""
echo "=============================================="
echo "2. qlib_data (行情数据)"
echo "=============================================="
if [ -d "/root/autodl-fs/qlibAssistant/qlib_data/cn_data" ]; then
    ls -la /root/autodl-fs/qlibAssistant/qlib_data/cn_data/
    echo "--- 最新交易日 ---"
    tail -1 /root/autodl-fs/qlibAssistant/qlib_data/cn_data/calendars/day.txt
    echo "--- 总大小 ---"
    du -sh /root/autodl-fs/qlibAssistant/qlib_data/
else
    echo "❌ /root/autodl-fs/qlibAssistant/qlib_data/cn_data 不存在"
fi

echo ""
echo "=============================================="
echo "3. mlruns (MLflow 实验数据)"
echo "=============================================="
if [ -d "/root/autodl-fs/qlibAssistant/mlruns" ]; then
    du -sh /root/autodl-fs/qlibAssistant/mlruns/
    exp_count=$(ls -d /root/autodl-fs/qlibAssistant/mlruns/*/ 2>/dev/null | wc -l)
    echo "实验数量: $exp_count"
    echo "--- 实验列表 ---"
    find /root/autodl-fs/qlibAssistant/mlruns -name "meta.yaml" -path "*/mlruns/*" | head -5 | while read f; do
        grep "name:" "$f" 2>/dev/null | head -1
    done
else
    echo "❌ /root/autodl-fs/qlibAssistant/mlruns 不存在"
fi

echo ""
echo "=============================================="
echo "4. ~/.qlibAssistant (mlruns 默认备份路径)"
echo "=============================================="
if [ -d "$HOME/.qlibAssistant" ]; then
    ls -la "$HOME/.qlibAssistant/"
    if [ -d "$HOME/.qlibAssistant/mlruns" ]; then
        du -sh "$HOME/.qlibAssistant/mlruns/"
    fi
else
    echo "不存在"
fi

echo ""
echo "=============================================="
echo "5. analysis (预测结果 CSV)"
echo "=============================================="
if [ -d "/root/autodl-fs/qlibAssistant/analysis" ]; then
    du -sh /root/autodl-fs/qlibAssistant/analysis/
    ls /root/autodl-fs/qlibAssistant/analysis/ | head -10
else
    echo "❌ analysis 目录不存在"
fi

echo ""
echo "=============================================="
echo "6. model_pkl (模型备份包)"
echo "=============================================="
if [ -d "/root/autodl-fs/qlibAssistant/model_pkl" ]; then
    du -sh /root/autodl-fs/qlibAssistant/model_pkl/
    ls -lh /root/autodl-fs/qlibAssistant/model_pkl/
else
    echo "不存在"
fi

echo ""
echo "=============================================="
echo "7. 磁盘整体空间"
echo "=============================================="
df -h /root/autodl-fs/qlibAssistant
