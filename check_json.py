import json

data = json.load(open('output/泰国采购需求.json', encoding='utf-8-sig'))
print('Keys:', list(data[0].keys()))
print('\n前 3 个 SKU 的规格:')
for i, d in enumerate(data[:3]):
    sku = d['平台SKU'][:30]
    spec = d.get('规格', 'NO SPEC')
    print(f"{i+1}. {sku}... -> {spec}")
