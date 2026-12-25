#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
合并csi800和csi1000股票池
"""

import os

# 股票池文件路径
base_path = "/root/autodl-fs/qlibAssistant/qlib_data/cn_data/instruments/"
csi800_file = os.path.join(base_path, "csi800.txt")
csi1000_file = os.path.join(base_path, "csi1000.txt")
output_file = os.path.join(base_path, "csi1800.txt")

# 读取csi800
csi800_stocks = set()
with open(csi800_file, 'r') as f:
    for line in f:
        parts = line.strip().split('\t')
        if len(parts) >= 3:
            stock_code = parts[0]
            start_date = parts[1]
            end_date = parts[2]
            csi800_stocks.add((stock_code, start_date, end_date))

print(f"csi800股票数量: {len(csi800_stocks)}")

# 读取csi1000
csi1000_stocks = set()
with open(csi1000_file, 'r') as f:
    for line in f:
        parts = line.strip().split('\t')
        if len(parts) >= 3:
            stock_code = parts[0]
            start_date = parts[1]
            end_date = parts[2]
            csi1000_stocks.add((stock_code, start_date, end_date))

print(f"csi1000股票数量: {len(csi1000_stocks)}")

# 合并股票池（去重）
all_stocks = csi800_stocks.union(csi1000_stocks)
print(f"合并后股票数量: {len(all_stocks)}")

# 写入新文件
with open(output_file, 'w') as f:
    for stock_code, start_date, end_date in sorted(all_stocks):
        f.write(f"{stock_code}\t{start_date}\t{end_date}\n")

print(f"已创建股票池文件: {output_file}")
