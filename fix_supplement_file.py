#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修复补充信息表的列名编码问题
"""
import pandas as pd

# 读取文件
input_file = 'config/5-采购补充信息表.xlsx'
output_file = 'config/5-采购补充信息表_fixed.xlsx'

print(f"读取文件：{input_file}")
df = pd.read_excel(input_file, engine='openpyxl')

print(f"原始列名：{df.columns.tolist()}")
print(f"行数：{len(df)}")

# 通过列索引重命名（假设列顺序固定）
if len(df.columns) >= 4:
    new_columns = {
        df.columns[0]: '平台SKU',      # 第 1 列
        df.columns[1]: '规格',          # 第 2 列
        df.columns[2]: '单价',          # 第 3 列
        df.columns[3]: '是否敏货'       # 第 4 列
    }
    
    df = df.rename(columns=new_columns)
    
    print(f"\n修复后的列名：{df.columns.tolist()}")
    print(f"\n前 3 行数据预览:")
    print(df[['平台SKU', '规格', '单价', '是否敏货']].head(3))
    
    # 保存修复后的文件
    df.to_excel(output_file, index=False, engine='openpyxl')
    print(f"\n✅ 已保存修复后的文件：{output_file}")
    print(f"\n请替换原文件：")
    print(f"  1. 备份原文件（可选）")
    print(f"  2. 将 {output_file} 重命名为 5-采购补充信息表.xlsx")
else:
    print("❌ 错误：列数不足 4 列")
