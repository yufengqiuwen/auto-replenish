#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试直接通过列索引读取规格数据
"""
import pandas as pd

# 读取补充信息表
df = pd.read_excel('config/5-采购补充信息表.xlsx', engine='openpyxl')

print("原始数据:")
print(f"列数：{len(df.columns)}")
print(f"行数：{len(df)}")

# 直接通过索引访问列数据
platform_sku = df.iloc[:, 0]  # 第 1 列：平台SKU
spec = df.iloc[:, 1]          # 第 2 列：规格
price = df.iloc[:, 2]         # 第 3 列：单价
is_sensitive = df.iloc[:, 3]  # 第 4 列：是否敏货

print("\n前 5 行规格数据:")
for i in range(min(5, len(df))):
    print(f"{i+1}. 平台SKU: {platform_sku.iloc[i]}")
    print(f"   规格：{spec.iloc[i]}")
    print(f"   单价：{price.iloc[i]}")
    print()

# 创建新的 DataFrame，使用正确的列名
new_df = pd.DataFrame({
    '平台SKU': platform_sku.astype(str).str.lower().str.strip(),
    '规格': spec,
    '单价': price,
    '是否敏货': is_sensitive
})

print("\n修复后的 DataFrame:")
print(new_df.head(5))

# 保存到 JSON 用于测试
import json
data = new_df.to_dict('records')
with open('output/test_supplement.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print("\n✅ 已保存到 output/test_supplement.json")
