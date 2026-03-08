import json

data = json.load(open('output/泰国采购需求.json', encoding='utf-8-sig'))
print('所有字段名:')
for key in data[0].keys():
    print(f"  - {repr(key)}")

print('\n前 3 个 SKU 的规格数据:')
for i, d in enumerate(data[:3]):
    values = list(d.values())
    print(f"\n{i+1}. 平台SKU: {values[0]}")
    print(f"   中文名称：{values[3]}")
    print(f"   规格：{values[4]}")  # 第 5 个字段应该是规格
