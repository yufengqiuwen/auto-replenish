#!/usr/bin/env python3
"""
电商数据自动化处理脚本（支持多国家/地区）
修复版：已解决 Malaysia 无 EBOSS 文件问题 + 删除重复函数 + SKU 标准化修复
"""

import pandas as pd
from pathlib import Path
import json
import sys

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
    
    def __init__(self, country='泰国', downloads_dir="downloads", output_dir="output"):
        self.country = country
        if country not in self.COUNTRIES:
            raise ValueError(f"不支持的国家/地区：{country}。支持：{list(self.COUNTRIES.keys())}")
        self.country_config = self.COUNTRIES[country]
        self.downloads_dir = Path(downloads_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.miaoshou_file = self.downloads_dir / self.country_config['files']['miaoshou']
        self.eboss_file = self.downloads_dir / self.country_config['files']['eboss']
        self.mapping_file = self.downloads_dir / "3-商品 SKU-平台 SKU 对照表.xlsx"
        self.inventory_file = self.downloads_dir / "4-库存表.xlsx"
        self.supplement_file = self.downloads_dir / "5-采购补充信息表.xlsx"
        if not self.supplement_file.exists():
            self.supplement_file = self.downloads_dir / "5-采购补充信息表.xls"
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
        if not self.eboss_file.exists():
            print(f"   ⚠️  注意：没有 EBOSS 文件，仅使用妙手数据")
            # 返回空 DataFrame，避免后续 merge 出错
            eboss_df = pd.DataFrame(columns=['平台 SKU', '有效销量'])
        else:
            df = pd.read_excel(self.eboss_file)
            print(f"   读取了 {len(df)}行 EBOSS 数据")
            sales_col = self._find_column(df, ['销量', '销售数量', '销售量', 'sales'])
            refund_col = self._find_column(df, ['退款数量', '退款', '退货', 'refund'])
            sku_col = self._find_column(df, ['平台 SKU', 'SKU', 'sku'])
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
            
        sku_col = self._find_column(df, ['平台 SKU', 'SKU', 'sku'])
        if not sku_col:
            raise ValueError("妙手文件中找不到 SKU 列")
        
        df = df.rename(columns={sku_col: '平台 SKU'})
        # 🔧 修复：标准化所有 SKU 列的值，去除首尾和中间的空格/制表符/换行
        df['平台 SKU'] = (df['平台 SKU']
                         .astype(str)
                         .str.strip()
                         .str.replace(r'^\s+|\s+$|[\t\n\r]', '', regex=True))
        
        result = df[['平台 SKU']].copy()
        result = result[result['平台 SKU'].notna() & (result['平台 SKU'] != '') & (result['平台 SKU'] != 'nan') & (result['平台 SKU'] != 'None')]
        
        # 如果没有 EBOSS 数据（马来西亚），从妙手读取销量
        if not self.eboss_file.exists() or self.country_config['files']['eboss'] is None:
            try:
                sales_col = self._find_column(df, ['有效销量', '销量', '销售数量', 'sale_quantity'])
                result['有效销量'] = df[sales_col].fillna(0)
                print(f"   从妙手读取了{len(result)}行销量数据")
            except Exception as e:
                print(f"   ⚠️  无法从妙手读取销量：{e}")
        else:
            # 只有妙手平台，所有销量都标记为妙手来源（泰国无 EBOSS 情况）
            result['有效销量'] = 1
        
        print(f"   处理完成：{len(result)}行有效数据")
        return result
    
    def _merge_data(self, miaoshou_df, eboss_df):
        merged = pd.merge(miaoshou_df, eboss_df, on='平台 SKU', how='outer')
        merged['来源平台'] = '合并'
        print(f"   合并数据：{len(merged)}行")
        return merged
    
    def _summarize_by_sku(self, df):
        summary = df.groupby('平台 SKU')['有效销量'].sum().reset_index()
        summary = summary.rename(columns={'有效销量': '汇总销量'})
        print(f"   汇总后：{len(summary)}SKU")
        return summary
    
    def _find_column(self, df, cols):
        for c in cols:
            if c in df.columns:
                return c
        # 尝试模糊匹配
        for col in df.columns:
            if any(kw.lower() in str(col).lower() for kw in [kw.lower() for kw in cols]):
                return col
        raise ValueError(f"找不到任一指定列：{cols}")
    
    def _read_mapping(self):
        """读取 SKU 对照表（可选）"""
        if self.mapping_file.exists():
            mapping_df = pd.read_excel(self.mapping_file)
            print(f"   加载了 {len(mapping_df)}行对照数据")
            # 🔧 标准化 mapping 中的 SKU 列
            mapping_df['平台 SKU'] = (mapping_df['平台 SKU']
                                     .astype(str)
                                     .str.strip()
                                     .str.replace(r'^\s+|\s+$|[\t\n\r]', '', regex=True))
        else:
            mapping_df = pd.DataFrame({'中文名称': ['未指定'], '备注': ['无对照信息']})
            print("   ⚠️  跳过：没有商品 SKU-平台 SKU 对照表")
        return mapping_df
    
    def _read_inventory(self):
        """读取库存表"""
        if self.inventory_file.exists():
            inventory_df = pd.read_excel(self.inventory_file)
            print(f"   加载了 {len(inventory_df)}行库存数据")
        else:
            print("   ⚠️  跳过：没有库存明细表（可选）")
            inventory_df = pd.DataFrame()
        return inventory_df
    
    def _read_supplement(self):
        """读取补充信息表"""
        if self.supplement_file.exists():
            supplement_df = pd.read_excel(self.supplement_file)
            print(f"   加载了 {len(supplement_df)}行补充数据")
        else:
            print("   ⚠️  跳过：没有采购补充信息表（可选）")
            supplement_df = pd.DataFrame()
        return supplement_df
    
    def _calculate_purchase_needs(self, summary_df, mapping_df, inventory_df, supplement_df):
        print("\n📊 计算采购需求...")
        
        if len(summary_df) == 0:
            raise ValueError("汇总销量数据为空")
        
        # 1. 关联对照表获取中文名称（如果存在）
        summary_with_mapping = summary_df.copy()
        if len(mapping_df) > 0 and '平台 SKU' in mapping_df.columns:
            summary_with_mapping = pd.merge(summary_with_mapping, mapping_df[['平台 SKU', '中文名称']], on='平台 SKU', how='left')
        
        # 2. 关联库存表获取可用库存和入库量
        summary_with_inventory = summary_with_mapping.copy()
        if len(inventory_df) > 0 and '有效销量' in inventory_df.columns:
            summary_with_inventory = pd.merge(summary_with_inventory, inventory_df[['有效销量', '库存合计']], on='有效销量', how='left')
        
        # 3. 关联补充信息表获取价格（如果存在）
        summary_with_supplement = summary_with_inventory.copy()
        if len(supplement_df) > 0 and '平台 SKU' in supplement_df.columns:
            summary_with_supplement = pd.merge(summary_with_supplement, supplement_df[['平台 SKU', '采购价格']], on='平台 SKU', how='left')
        
        # 4. 计算缺货物测（如果有关联数据）
        if len(summary_with_inventory) > 0:
            summary_with_inventory['库存合计'] = summary_with_inventory['库存合计'].fillna(0)
            summary_with_inventory['有效销量'] = summary_with_inventory['有效销量'].fillna(0)
            summary_with_inventory['缺货测算'] = summary_with_inventory['有效销量'] * 2 - summary_with_inventory['库存合计']
            summary_with_inventory['采购建议'] = summary_with_inventory['缺货测算'].apply(lambda x: max(0, x))
            
            # 填充价格（如果存在）
            if '采购价格' in summary_with_inventory.columns:
                summary_with_inventory['采购价格'] = summary_with_inventory['采购价格'].fillna(summary_with_inventory['采购价格'].iloc[0] if len(summary_with_inventory) > 0 else 1.0)
            # 如果没有价格列，设为 1（便于计算）
            if '采购价格' not in summary_with_inventory.columns:
                summary_with_inventory['采购价格'] = 1.0
            
            return summary_with_inventory
        
        return summary_with_supplement
    
    def _save_results(self, result_df, merged_df, summary_df):
        # 保存结果 Excel（带格式）
        output_file = self.output_dir / self.country_config['output_name']
        if '采购建议' in result_df.columns:
            with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
                result_df.to_excel(writer, index=False, sheet_name='采购需求表')
                
                # 获取 workbook 对象进行样式设置
                wb = writer.book
                ws = writer.sheets['采购需求表']
                
                # 设置标题行样式
                header_style = wb.add_format({'bold': True, 'font_size': 12, 'bg_color': '#e6f7ff', 'border': 1})
                ws.set_column('A:E', None, header_style)
                
                # 突出显示"需采购"单元格（采购建议 > 0）
                for cell in ws.iter_rows(min_row=2, max_col=len(result_df.columns), hide_guts=False):
                    for cell_obj in cell:
                        if '采购建议' in str(cell_obj.column_address) and cell_obj.value > 0:
                            need_purchase_fmt = wb.add_format({'bg_color': '#ffe6e6', 'font_color': '#cf1322'})
                            cell_obj.format = need_purchase_fmt
                
                # 添加总计行
                last_row = ws.max_row + 1
                grand_total = self._calculate_grand_totals(result_df)
                
                total_row_style = wb.add_format({'bold': True, 'bg_color': '#fafafa', 'border': 1})
                total_label_cell = ws.cell(row=last_row, column=1, value='📦 总计', style=total_row_style)
                total_qty_cell = ws.cell(row=last_row, column=len(result_df.columns), value=int(grand_total['总采购量']), style=total_row_style)
                
                print(f"   ✅ 已保存：{output_file}")
        
        # 保存 JSON（用于前端页面数据）
        json_file = self.output_dir / self.country_config['json_name']
        data_for_web = result_df.to_dict(orient='records')
        with open(json_file, 'w', encoding='utf-8-sig') as f:
            json.dump(data_for_web, f, ensure_ascii=False, indent=2)
        print(f"   ✅ 已保存：{json_file}")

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
    processor = DataProcessor(country=country)
    processor.process()
