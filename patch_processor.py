#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修补 processor.py，添加通过列索引读取规格的代码
"""
import re

# 读取文件
with open('src/processor.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 找到_load_supplement_data 函数中的规格列处理部分
# 查找： # 查找是否敏货列 ... 到 return supplement_df

old_code = """            # 查找是否敏货列
            sensitive_col = None
            for col in supplement_df.columns:
                if '敏货' in str(col) or '敏感' in str(col):
                    sensitive_col = col
                    break
            if sensitive_col:
                supplement_df = supplement_df.rename(columns={sensitive_col: '是否敏货'})
            
            # ✅ 新增：查找规格列
            spec_col = None
            for col in supplement_df.columns:
                if '规格' in str(col) or 'spec' in str(col).lower():
                    spec_col = col
                    break
            if spec_col:
                supplement_df = supplement_df.rename(columns={spec_col: '规格'})
            else:
                # 如果没有找到规格列，添加空列
                supplement_df['规格'] = ''"""

new_code = """            # 查找是否敏货列
            sensitive_col = None
            for col in supplement_df.columns:
                if '敏货' in str(col) or '敏感' in str(col):
                    sensitive_col = col
                    break
            if sensitive_col:
                supplement_df = supplement_df.rename(columns={sensitive_col: '是否敏货'})
            
            # ✅ 新增：通过列索引读取规格列（避免编码问题）
            # 假设补充信息表的列顺序固定：平台SKU、规格、单价、是否敏货
            if len(supplement_df.columns) >= 2:
                # 直接将第 2 列（索引 1）重命名为"规格"
                old_name = supplement_df.columns[1]
                supplement_df = supplement_df.rename(columns={old_name: '规格'})
                print(f"   ✅ 已加载规格列（第 2 列），样本值：{supplement_df['规格'].iloc[0] if len(supplement_df) > 0 else 'N/A'}")
            else:
                supplement_df['规格'] = ''
                print("   ⚠️ 列数不足，使用空规格列")"""

if old_code in content:
    content = content.replace(old_code, new_code)
    with open('src/processor.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("✅ processor.py 已更新")
else:
    print("❌ 未找到要替换的代码段")
    print("可能代码格式有所不同")
