#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
电商数据自动化处理脚本（支持多国家/地区）
修复版：已解决 Malaysia 无 EBOSS 文件问题 + 删除重复函数 + SKU 标准化修复
"""

import pandas as pd
from pathlib import Path
import json
import sys
import os
import traceback
from datetime import datetime

# 获取脚本所在目录作为基础路径
SCRIPT_DIR = Path(__file__).parent.parent.absolute()

# 设置日志文件
LOG_FILE = None

def log(msg):
    """输出日志到控制台和文件"""
    timestamp = datetime.now().strftime('%H:%M:%S')
    line = f"[{timestamp}] {msg}"
    print(line, flush=True)
    global LOG_FILE
    if LOG_FILE is None:
        LOG_FILE = open(SCRIPT_DIR / 'processor.log', 'a', encoding='utf-8')
    LOG_FILE.write(line + '\n')
    LOG_FILE.flush()

# Fix Windows console encoding issues
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

class DataProcessor:
    COUNTRIES = {
        '泰国': {
            'files': {
                'miaoshou': 'Thai/1-妙手泰国.xlsx',
                'eboss': 'Thai/1-EBOSS 泰国.xls',
                'mapping': '3-商品 SKU-平台 SKU 对照表.xlsx',
                'inventory': '4-库存表.xlsx',
                'supplement': '5-采购补充信息表.xlsx',
            },
            'output_name': '泰国采购需求统计表',
            'json_name': '泰国采购需求.json'
        },
        '马来西亚': {
            'files': {
                'miaoshou': 'Malaysian/1-妙手马来西亚.xlsx',
                'eboss': None,  # 马来西亚还没有开本土店，没有 EBOSS 文件
                'mapping': '3-商品 SKU-平台 SKU 对照表.xlsx',
                'inventory': '4-库存表.xlsx',
                'supplement': '5-采购补充信息表.xlsx',
            },
            'output_name': '马来西亚采购需求统计表',
            'json_name': '马来西亚采购需求.json'
        }
    }

    def __init__(self, country='泰国', downloads_dir=None, output_dir=None):
        self.country = country
        if country not in self.COUNTRIES:
            raise ValueError(f"不支持的国家/地区：{country}。支持：{list(self.COUNTRIES.keys())}")
        self.country_config = self.COUNTRIES[country]
        
        # 使用 SCRIPT_DIR 作为基础路径
        self.downloads_dir = Path(downloads_dir) if downloads_dir else SCRIPT_DIR / "downloads"
        self.output_dir = Path(output_dir) if output_dir else SCRIPT_DIR / "output"
        self.output_dir.mkdir(exist_ok=True)
        
        # ✅ 修复：马来西亚没有 EBOSS 文件时用特殊标记路径
        eboss_path = self.country_config['files']['eboss']
        if eboss_path is not None:
            self.eboss_file = self.downloads_dir / eboss_path
        else:
            self.eboss_file = Path(self.downloads_dir) / "_NO_EBOSS_FILE"  # 特殊标记
        
        self.miaoshou_file = self.downloads_dir / self.country_config['files']['miaoshou']
        # 修复：对照表、库存表在 Thai/ 或 Malaysian/ 子目录下
        country_dir = 'Thai' if country == '泰国' else 'Malaysian'
        self.mapping_file = self.downloads_dir / country_dir / "3-商品SKU-平台SKU对照表.xlsx"
        self.inventory_file = self.downloads_dir / country_dir / "4-库存表.xlsx"
        # ✅ 修改：补充信息表统一从 config 目录读取（泰国和马来西亚共用）
        self.supplement_file = SCRIPT_DIR / "config" / "5-采购补充信息表.xlsx"
        if not self.supplement_file.exists():
            # 兼容旧版本：如果 config 目录没有，再尝试从国家目录读取
            self.supplement_file = self.downloads_dir / country_dir / "5-采购补充信息表.xlsx"
            if not self.supplement_file.exists():
                self.supplement_file = self.downloads_dir / country_dir / "5-采购补充信息表.xls"
        print(f"\n{'='*60}")
        print(f"🌍 当前处理国家/地区：{country}")
        print(f"{'='*60}")

    def process(self):
        print("="*60)
        print("🚀 开始数据处理流程")
        print("="*60)
        print(f"\n📊 步骤 1: 处理 EBOSS 数据 ({self.country})...")
        eboss_df = self._process_eboss()
        print("\n📊 步骤 2: 读取妙手数据 ({self.country})...")
        miaoshou_df = self._read_miaoshou()
        print("\n📊 步骤 3: 合并妙手和 EBOSS 数据...")
        merged_df = self._merge_data(miaoshou_df, eboss_df)
        print("\n📊 步骤 4: 按平台 SKU 汇总有效销量...")
        summary_df = self._summarize_by_sku(merged_df)
        print("\n📊 步骤 5: 读取对照表、库存表、补充信息表...")
        mapping_df = self._read_mapping()
        inventory_df = self._read_inventory()
        supplement_df = self._read_supplement()
        print("\n📊 步骤 6: 关联数据并计算采购需求...")
        result_df = self._calculate_purchase_needs(summary_df, mapping_df, inventory_df, supplement_df)
        print("\n📊 步骤 7: 保存结果...")
        self._save_results(result_df, merged_df, summary_df)
        print("\n" + "="*60)
        print("✅ 数据处理完成！")
        print(f"📁 输出目录：{self.output_dir}")
        print("="*60)
        return result_df

    def _process_eboss(self):
        # ✅ 修复：马来西亚没有 EBOSS 文件，直接返回空 DataFrame
        if not self.eboss_file.exists():
            print(f"   ⚠️  注意：没有 EBOSS 文件（马来西亚正常情况），仅使用妙手数据")
            eboss_df = pd.DataFrame(columns=['平台 SKU', '有效销量'])
        else:
            df = pd.read_excel(self.eboss_file)
            print(f"   读取了 {len(df)}行 EBOSS 数据")
            sales_col = self._find_column(df, ['销量', '销售数量', '销售量', 'sales'], file_hint=str(self.eboss_file))
            refund_col = self._find_column(df, ['退款数量', '退款', '退货', 'refund'], file_hint=str(self.eboss_file))
            sku_col = self._find_column(df, ['平台SKU', '平台 SKU', 'SKU', 'sku'], file_hint=str(self.eboss_file))
            if not sales_col:
                raise ValueError("EBOSS 文件中找不到销量列")
            if not refund_col:
                df['有效销量'] = df[sales_col]
            else:
                df['有效销量'] = df[sales_col] - df[refund_col]
                print(f"   计算有效销量 = {sales_col} - {refund_col}")
            if sku_col:
                df = df.rename(columns={sku_col: '平台 SKU'})
                # 🔧 修复：标准化 SKU 值，去除首尾和中间的空格/制表符/换行
                df['平台 SKU'] = (df['平台 SKU']
                                 .astype(str)
                                 .str.strip()  # 去除首尾空格
                                 .str.replace(r'^\s+|\s+$|[\t\n\r]', '', regex=True))
            result = df[['平台 SKU', '有效销量']].copy()
            result = result[result['平台 SKU'].notna() & (result['平台 SKU'] != '') & (result['平台 SKU'] != 'nan') & (result['平台 SKU'] != 'None')]
            print(f"   处理完成：{len(result)}行有效数据")
            eboss_df = result

        return eboss_df

    def _read_miaoshou(self):
        if not self.miaoshou_file.exists():
            raise FileNotFoundError(f"找不到妙手文件：{self.miaoshou_file}")
        df = pd.read_excel(self.miaoshou_file)
        print(f"   读取了 {len(df)}行妙手数据")

        # 🔧 修复：先填充空值避免后续处理报错
        for col in list(df.columns):
            df[col] = df[col].fillna('')

        sku_col = self._find_column(df, ['平台SKU', '平台 SKU', 'SKU', 'sku'], file_hint=str(self.miaoshou_file))
        if not sku_col:
            raise ValueError(f"妙手文件中找不到 SKU 列\n   文件：{self.miaoshou_file}\n   可用列：{list(df.columns)}")

        df = df.rename(columns={sku_col: '平台 SKU'})
        # 🔧 修复：标准化所有 SKU 列的值，去除首尾和中间的空格/制表符/换行
        df['平台 SKU'] = (df['平台 SKU']
                         .astype(str)
                         .str.strip()
                         .str.replace(r'^\s+|\s+$|[\t\n\r]', '', regex=True))

        result = df[['平台 SKU']].copy()
        result = result[result['平台 SKU'].notna() & (result['平台 SKU'] != '') & (result['平台 SKU'] != 'nan') & (result['平台 SKU'] != 'None')]

        # ✅ 修复：无论是否有 EBOSS 文件，都读取妙手的有效销量
        # 优先读取"有效销量"列，如果不存在则读取"有效订单量"
        try:
            sales_col = None
            # 先尝试找"有效销量"列
            for col in df.columns:
                if col == '有效销量':
                    sales_col = col
                    break
            # 如果没有"有效销量"，再找其他列
            if not sales_col:
                sales_col = self._find_column(df, ['有效订单量', '销量', '销售数量', 'sale_quantity'])
            
            if sales_col and len(df[sales_col]) > 0:
                result['有效销量'] = pd.to_numeric(df[sales_col], errors='coerce').fillna(0)
                print(f"   ✅ 从妙手读取了{len(result)}行销量数据（列：{sales_col}）")
            else:
                print(f"   ⚠️  妙手文件中没有销量相关列，设置有效销量为 0")
                result['有效销量'] = 0
        except Exception as e:
            print(f"   ⚠️  无法从妙手读取销量：{e}")
            result['有效销量'] = 0

        print(f"   处理完成：{len(result)}行有效数据")
        return result

    def _merge_data(self, miaoshou_df, eboss_df):
        # 修复：处理马来西亚无 EBOSS 数据的情况
        if len(eboss_df) == 0:
            # 只有妙手数据，直接添加来源平台标记并返回
            print("   ⚠️  检测到无 EBOSS 数据（马来西亚情况），仅使用妙手数据...")
            merged = miaoshou_df.copy()
            merged['来源平台'] = '妙手'
            # 确保有效销量列存在（妙手数据已包含）
            if '有效销量' not in merged.columns:
                merged['有效销量'] = 0
            print(f"   ✅ 合并数据：{len(merged)}行（仅妙手渠道）")
            return merged
        
        # ✅ 修复：先按平台SKU汇总，避免笛卡尔积
        # 妙手数据按SKU汇总
        miaoshou_summary = miaoshou_df.groupby('平台 SKU')['有效销量'].sum().reset_index()
        # EBOSS数据按SKU汇总
        eboss_summary = eboss_df.groupby('平台 SKU')['有效销量'].sum().reset_index()
        
        # 正常合并逻辑 - 使用outer join合并汇总后的数据
        merged = pd.merge(miaoshou_summary, eboss_summary, on='平台 SKU', how='outer', suffixes=('_妙手', '_EBOSS'))
        merged['来源平台'] = '合并'
        
        # 合并有效销量
        merged['有效销量'] = merged['有效销量_妙手'].fillna(0) + merged['有效销量_EBOSS'].fillna(0)
        merged = merged.drop(columns=['有效销量_妙手', '有效销量_EBOSS'], errors='ignore')
        
        print(f"   📊 合并数据：{len(merged)}行（妙手 + EBOSS，已按SKU汇总）")
        return merged

    def _summarize_by_sku(self, df):
        # 🔧 修复：按平台SKU汇总有效销量
        summary = df.groupby('平台 SKU')['有效销量'].sum().reset_index()
        summary = summary.rename(columns={'有效销量': '汇总销量'})
        print(f"   汇总后：{len(summary)}SKU")
        return summary

    def _find_column(self, df, cols, file_hint=""):
        for c in cols:
            if c in df.columns:
                return c
        # 尝试模糊匹配
        for col in df.columns:
            if any(kw.lower() in str(col).lower() for kw in [kw.lower() for kw in cols]):
                return col
        # 提供更详细的错误信息
        available_cols = list(df.columns)
        error_msg = f"找不到指定列：{cols}"
        if file_hint:
            error_msg += f"\n   文件：{file_hint}"
        error_msg += f"\n   可用列：{available_cols}"
        raise ValueError(error_msg)

    def _read_mapping(self):
        """读取 SKU 对照表（可选）"""
        if self.mapping_file.exists():
            mapping_df = pd.read_excel(self.mapping_file)
            print(f"   加载了 {len(mapping_df)}行对照数据")
            # 🔧 查找平台SKU列（可能是"平台SKU"或"平台 SKU"）
            platform_sku_col = None
            for col in mapping_df.columns:
                if '平台' in str(col) and 'SKU' in str(col).upper():
                    platform_sku_col = col
                    break
            if platform_sku_col:
                mapping_df = mapping_df.rename(columns={platform_sku_col: '平台 SKU'})
                # 🔧 标准化 mapping 中的 SKU 列（转小写用于匹配）
                mapping_df['平台 SKU'] = (mapping_df['平台 SKU']
                                         .astype(str)
                                         .str.strip()
                                         .str.replace(r'^\s+|\s+$|[\t\n\r]', '', regex=True)
                                         .str.lower())  # 转小写
            # 查找商品SKU列
            product_sku_col = None
            for col in mapping_df.columns:
                if '商品' in str(col) and 'SKU' in str(col).upper():
                    product_sku_col = col
                    break
            if product_sku_col:
                mapping_df = mapping_df.rename(columns={product_sku_col: '商品 SKU'})
        else:
            mapping_df = pd.DataFrame({'平台 SKU': [''], '商品 SKU': [''], '中文名称': ['未指定']})
            print("   ⚠️  跳过：没有商品 SKU-平台 SKU 对照表")
        return mapping_df

    def _read_inventory(self):
        """读取库存表"""
        if self.inventory_file.exists():
            inventory_df = pd.read_excel(self.inventory_file)
            print(f"   加载了 {len(inventory_df)}行库存数据")
            # 查找商品SKU列
            product_sku_col = None
            for col in inventory_df.columns:
                if '商品' in str(col) and 'SKU' in str(col).upper():
                    product_sku_col = col
                    break
            if product_sku_col:
                inventory_df = inventory_df.rename(columns={product_sku_col: '商品 SKU'})
                # 标准化SKU
                inventory_df['商品 SKU'] = (inventory_df['商品 SKU']
                                           .astype(str)
                                           .str.strip()
                                           .str.replace(r'^\s+|\s+$|[\t\n\r]', '', regex=True))
            # 查找可用库存和在途库存列
            available_col = None
            transit_col = None
            for col in inventory_df.columns:
                if '可用' in str(col):
                    available_col = col
                elif '在途' in str(col):
                    transit_col = col
            if available_col:
                inventory_df = inventory_df.rename(columns={available_col: '可用库存'})
            if transit_col:
                inventory_df = inventory_df.rename(columns={transit_col: '在途库存'})
        else:
            print("   ⚠️  跳过：没有库存明细表（可选）")
            inventory_df = pd.DataFrame()
        return inventory_df

    def _read_supplement(self):
        """读取补充信息表"""
        if self.supplement_file.exists():
            supplement_df = pd.read_excel(self.supplement_file)
            print(f"   加载了 {len(supplement_df)}行补充数据")
            # 查找平台SKU列
            platform_sku_col = None
            for col in supplement_df.columns:
                if '平台' in str(col) and 'SKU' in str(col).upper():
                    platform_sku_col = col
                    break
            if platform_sku_col:
                supplement_df = supplement_df.rename(columns={platform_sku_col: '平台 SKU'})
                # 标准化SKU（转小写用于匹配）
                supplement_df['平台 SKU'] = (supplement_df['平台 SKU']
                                            .astype(str)
                                            .str.strip()
                                            .str.replace(r'^\s+|\s+$|[\t\n\r]', '', regex=True)
                                            .str.lower())
            # 查找单价/价格列
            price_col = None
            for col in supplement_df.columns:
                if '单价' in str(col) or '价格' in str(col) or 'price' in str(col).lower():
                    price_col = col
                    break
            if price_col:
                supplement_df = supplement_df.rename(columns={price_col: '采购价格'})
            
            # 查找是否敏货列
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
                print("   ⚠️ 列数不足，使用空规格列")
        else:
            print("   ⚠️  跳过：没有采购补充信息表（可选）")
            supplement_df = pd.DataFrame()
        return supplement_df

    def _calculate_purchase_needs(self, summary_df, mapping_df, inventory_df, supplement_df):
        print("\n📊 计算采购需求...")

        if len(summary_df) == 0:
            raise ValueError("汇总销量数据为空")

        # 1. 关联对照表获取中文名称和商品SKU（如果存在）
        summary_with_mapping = summary_df.copy()
        # 🔧 添加小写SKU列用于匹配
        summary_with_mapping['平台 SKU_lower'] = summary_with_mapping['平台 SKU'].str.lower()
        
        if len(mapping_df) > 0 and '平台 SKU' in mapping_df.columns:
            # 用小写列进行合并
            summary_with_mapping = pd.merge(
                summary_with_mapping, 
                mapping_df[['平台 SKU', '商品 SKU', '中文名称']], 
                left_on='平台 SKU_lower', 
                right_on='平台 SKU', 
                how='left',
                suffixes=('', '_mapping')
            )
            # 删除临时列
            summary_with_mapping = summary_with_mapping.drop(columns=['平台 SKU_lower', '平台 SKU_mapping'], errors='ignore')
        
        # 确保商品SKU和中文名称列存在
        if '商品 SKU' not in summary_with_mapping.columns:
            summary_with_mapping['商品 SKU'] = ''
        if '中文名称' not in summary_with_mapping.columns:
            summary_with_mapping['中文名称'] = ''

        # 2. 关联库存表获取可用库存和在途库存（通过商品SKU关联）
        summary_with_inventory = summary_with_mapping.copy()
        if len(inventory_df) > 0 and '商品 SKU' in inventory_df.columns:
            # 通过商品SKU关联库存
            summary_with_inventory = pd.merge(summary_with_inventory, inventory_df[['商品 SKU', '可用库存', '在途库存']], on='商品 SKU', how='left')
        
        # 确保库存列存在（默认为0）
        for col in ['可用库存', '在途库存']:
            if col not in summary_with_inventory.columns:
                summary_with_inventory[col] = 0

        # 3. 关联补充信息表获取价格和是否敏货（通过平台SKU关联）
        summary_with_supplement = summary_with_inventory.copy()
        # 🔧 添加小写SKU列用于匹配补充信息表
        summary_with_supplement['平台 SKU_lower'] = summary_with_supplement['平台 SKU'].str.lower()
        
        if len(supplement_df) > 0 and '平台 SKU' in supplement_df.columns:
            # 准备要合并的列
            merge_cols = ['平台 SKU']
            if '采购价格' in supplement_df.columns:
                merge_cols.append('采购价格')
            if '是否敏货' in supplement_df.columns:
                merge_cols.append('是否敏货')
            if '规格' in supplement_df.columns:
                merge_cols.append('规格')  # ✅ 新增：合并规格列
            
            if len(merge_cols) > 1:
                summary_with_supplement = pd.merge(
                    summary_with_supplement, 
                    supplement_df[merge_cols], 
                    left_on='平台 SKU_lower',
                    right_on='平台 SKU',
                    how='left',
                    suffixes=('', '_supp')
                )
                # 删除临时列
                summary_with_supplement = summary_with_supplement.drop(columns=['平台 SKU_lower', '平台 SKU_supp'], errors='ignore')
        
        # 确保采购价格列存在（默认为0）
        if '采购价格' not in summary_with_supplement.columns:
            summary_with_supplement['采购价格'] = 0
        
        # 确保是否敏货列存在（默认为"否"），并处理空值
        if '是否敏货' not in summary_with_supplement.columns:
            summary_with_supplement['是否敏货'] = '否'
        else:
            # 处理空值和nan
            summary_with_supplement['是否敏货'] = summary_with_supplement['是否敏货'].fillna('否')
            summary_with_supplement['是否敏货'] = summary_with_supplement['是否敏货'].apply(lambda x: '否' if str(x).lower() in ['nan', 'none', ''] else str(x))
        
        # ✅ 新增：确保规格列存在（默认为空字符串）
        if '规格' not in summary_with_supplement.columns:
            summary_with_supplement['规格'] = ''
        else:
            # 处理空值和 nan
            summary_with_supplement['规格'] = summary_with_supplement['规格'].fillna('')
        
        # 4. 计算缺货物测和采购建议
        summary_with_supplement['可用库存'] = summary_with_supplement['可用库存'].fillna(0).astype(float)
        summary_with_supplement['在途库存'] = summary_with_supplement['在途库存'].fillna(0).astype(float)
        summary_with_supplement['汇总销量'] = summary_with_supplement['汇总销量'].fillna(0).astype(float)
        summary_with_supplement['采购价格'] = summary_with_supplement['采购价格'].fillna(0).astype(float)
        
        # 计算库存合计
        summary_with_supplement['库存合计'] = summary_with_supplement['可用库存'] + summary_with_supplement['在途库存']
        
        # 计算缺货物测和采购建议
        summary_with_supplement['缺货测算'] = summary_with_supplement['汇总销量'] * 2 - summary_with_supplement['库存合计']
        summary_with_supplement['采购建议'] = summary_with_supplement['缺货测算'].apply(lambda x: max(0, x))

        return summary_with_supplement

    def _save_results(self, result_df, merged_df, summary_df):
        # 保存结果 Excel
        output_file = self.output_dir / f"{self.country_config['output_name']}.xlsx"
        if '采购建议' in result_df.columns:
            # 使用 openpyxl 引擎（无需额外安装）
            with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
                result_df.to_excel(writer, index=False, sheet_name='采购需求表')
                print(f"   ✅ 已保存：{output_file}")

        # 保存 JSON（用于前端页面数据）- 格式化输出 Web 需要的字段
        json_file = self.output_dir / self.country_config['json_name']
        
        # 准备 Web 需要的字段 - 按有效销量降序排序
        web_data = []
        # 先按有效销量排序
        result_df_sorted = result_df.sort_values('汇总销量', ascending=False)
        
        for _, row in result_df_sorted.iterrows():
            web_row = {
                '平台 SKU': str(row.get('平台 SKU', '')),
                '有效销量': float(row.get('汇总销量', 0)),
                '商品 SKU': str(row.get('商品 SKU', '')),
                '中文名称': str(row.get('中文名称', '')),
                '规格': str(row.get('规格', '')),  # ✅ 新增：规格列
                '可用库存': float(row.get('可用库存', 0)),
                '在途库存': float(row.get('在途库存', 0)),
                '库存合计': float(row.get('库存合计', 0)),
                '缺货测算': float(row.get('缺货测算', 0)),
                '采购数量': float(row.get('采购建议', 0)),
                '采购价格': float(row.get('采购价格', 0)),
                '是否敏货': str(row.get('是否敏货', '否'))
            }
            web_data.append(web_row)
        
        with open(json_file, 'w', encoding='utf-8-sig') as f:
            json.dump(web_data, f, ensure_ascii=False, indent=2)
        print(f"   ✅ 已保存：{json_file}")
        
        # 保存合并数据（用于调试和记录）
        merged_file = self.output_dir / f"{self.country}_合并数据.xlsx"
        with pd.ExcelWriter(merged_file, engine='openpyxl') as writer:
            merged_df.to_excel(writer, index=False, sheet_name='合并数据')
        print(f"   ✅ 已保存：{merged_file}")

    def _calculate_grand_totals(self, df):
        """计算总采购量"""
        total = df['采购建议'].sum() if '采购建议' in df.columns else 0
        return {'总采购量': total}

    def run_from_web_ui_path(self):
        """从 Web UI 路径运行（自动检测 output 目录）"""
        try:
            self.process()
        except FileNotFoundError as e:
            if '妙手' in str(e) or 'EBOSS' in str(e):
                msg = f"❌ {e}"
                msg += "\n\n请确认数据文件路径："
                msg += f"\n   妙手文件：{self.miaoshou_file}"
                if self.country == '马来西亚':
                    msg += "\n   ⚠️  马来西亚目前只有妙手渠道，无 EBOSS 文件（正常）"
                else:
                    msg += f"\n   EBOSS 文件：{self.eboss_file}"
            else:
                msg = str(e)
            print(msg)
            raise

if __name__ == '__main__':
    country = sys.argv[1] if len(sys.argv) > 1 else '泰国'
    
    print(f"\n{'='*60}")
    print(f"🌍 Auto-Replenish Data Processing")
    print(f"当前处理国家/地区：{country}")
    print(f"{'='*60}")
    
    # 创建处理器实例（会自动检测数据文件）
    processor = DataProcessor(country=country)
    
    try:
        processor.process()
        
        # 验证输出文件是否成功生成
        output_file = processor.output_dir / processor.country_config['output_name']
        json_file = processor.output_dir / processor.country_config['json_name']
        
        if output_file.exists():
            print(f"\n{'='*60}")
            print(f"✅ 数据集生成成功！")
            print(f"📄 Excel: {output_file.name}")
            print(f"📊 JSON: {json_file.name}")
            rows = len(processor.summary_df) if 'summary_df' in locals() else 0
            print(f"📈 汇总后：{rows}SKU")
    except FileNotFoundError as e:
        if '妙手' in str(e):
            msg = f"\n❌ {e}\n\n请确认数据文件路径："
            msg += f"\n   妙手文件：{processor.miaoshou_file}\n"
            msg += f"   👉 马来西亚目前只有妙手渠道，如果数据文件不存在是正常的。\n"
        elif 'EBOSS' in str(e):
            msg = f"\n❌ {e}\n\n请确认数据文件路径："
            msg += f"\n   EBOSS 文件：{processor.eboss_file}\n"
            msg += f"   👉 泰国必须有 EBOSS 文件，马来西亚则不需要。\n"
        else:
            msg = f"\n❌ {e}\n\n请检查处理器配置和文件路径。\n"
        print(msg)
    except Exception as e:
        print(f"\n⚠️  意外错误：{type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        # 检查 processor 是否有 merged_df 属性
        if hasattr(processor, 'merged_df') and len(processor.merged_df) == 0:
            print("💡 提示：数据集为空，可能是马来西亚无数据的情况")
        raise

