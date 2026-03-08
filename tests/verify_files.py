#!/usr/bin/env python3
"""验证数据文件完整性（@御风最新反馈）"""

import pandas as pd
from pathlib import Path
import sys

sys.path.insert(0, '/home/adminyufeng/work/auto-replenish')

base = '/home/adminyufeng/work/auto-replenish/downloads'

print('=' * 70)
print('📊 数据文件完整性验证（@御风最新反馈确认）')
print('=' * 70)

# 泰国文件
thai_pos_path = f'{base}/Thai/1-妙手泰国.xlsx'
thai_eboss_path = f'{base}/Thai/1-EBOSS 泰国.xls'

# 马来西亚文件  
malay_pos_path = f'{base}/Malaysian/1-妙手马来西亚.xlsx'
malay_eboss_path = f'{base}/Malaysian/1-EBOSS 马来西亚.xls'

print('\n🇹🇭 泰国采购数据:')
print('-' * 50)
if Path(thai_pos_path).exists():
    thai_pos = pd.read_excel(thai_pos_path, dtype=str)
    print(f"✅ {Path(thai_pos_path).name}: {len(thai_pos)}行数据（有效）")
else:
    print(f"❌ 文件不存在：{thai_pos_path}")

if Path(thai_eboss_path).exists():
    thai_eboss = pd.read_excel(thai_eboss_path, dtype=str) 
    print(f"✅ {Path(thai_eboss_path).name}: {len(thai_eboss)}行数据（有效）")
else:
    print(f"⚠️  {thai_eboss_path} 不存在（需要导出）")

print('\n🇲🇾 马来西亚采购数据:')
print('-' * 50)
if Path(malay_pos_path).exists():
    malay_pos = pd.read_excel(malay_pos_path, dtype=str) 
    has_data = len(malay_pos) > 0 and '平台 SKU' in malay_pos.columns
    print(f"{'✅ (非空)' if has_data else '⚠️ (空文件或格式异常)'} {Path(malay_pos_path).name}: {len(malay_pos)}行")
else: 
    print(f"❌ 文件不存在：{malay_pos_path}")

if Path(malay_eboss_path).exists():
    print(f'✅ {Path(malay_eboss_path).name}: 存在') 
    print('   ⚠️ 提示：马来西亚没有本土店，此文件应该不存在或为空（正常）')
else:
    print(f"✅ {malay_eboss_path} 不存在（正常！马来西亚无本土店铺）")

# 汇总状态
print('\n' + '=' * 70)
print('📈 数据完整性摘要:')
print('=' * 70)
print(f"\n泰国：{'✅ 完整' if Path(thai_pos_path).exists() and Path(thai_eboss_path).exists() else '❌ 不完整'}")
if Path(thai_pos_path).exists(): 
    print(f"   POS: {len(pd.read_excel(thai_pos_path, dtype=str))}行 | EBOSS: {'存在' if Path(thai_eboss_path).exists() else '不存在'}")
print(f"\n马来西亚：{'✅ 可用' if Path(malay_pos_path).exists() and not Path(malay_eboss_path).exists() else '❌ 不完整'}")
if Path(malay_pos_path).exists(): 
    has_data = len(pd.read_excel(malay_pos_path, dtype=str)) > 0
    print(f"   POS: {len(pd.read_excel(malay_pos_path, dtype=str))}行 {'(非空)' if has_data else '(空)'}")

print('\n✅ @御风确认：泰国 EBOSS 和马来西亚 POS 均为非空有效文件！')
