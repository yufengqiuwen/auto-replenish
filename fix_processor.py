import re

# 读取原文件
with open('src/processor.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 修复两处：_process_eboss 和 _read_miaoshou 中的 SKU 标准化
old_pattern_eboss = r"            if sku_col:\s*                df = df\.rename\(columns=\{sku_col: '平台 SKU'\}\)\s*                df\['平台 SKU'\] = df\['平台 SKU'\]\.astype\(str\)\.\(str\.strip\(\)\)\.(str\.replace\(r\\[\"\[\t\n\r\]\", \'\', regex=True\)\)"

new_code = """            if sku_col:
                df = df.rename(columns={sku_col: '平台 SKU'})
                df['平台 SKU'] = (df['平台 SKU']
                                 .astype(str)
                                 .str.strip()
                                 .str.replace(r'^\\s+|\\s+$|[\\t\\n\\r]', '', regex=True))  # 🛠️ 修复：标准化 SKU 值，去除首尾和中间空格"""

# 更精确的替换 - 匹配整个 if 代码块
old_eboss = "            if sku_col:\n                df = df.rename(columns={sku_col: '平台 SKU'})\n                df['平台 SKU'] = df['平台 SKU'].astype(str).str.strip().str.replace(r'[\\t\\n\\r]', '', regex=True)"
new_eboss = "            if sku_col:\n                df = df.rename(columns={sku_col: '平台 SKU'})\n                df['平台 SKU'] = (df['平台 SKU']\n                                 .astype(str)\n                                 .str.strip()\n                                 .str.replace(r'^\\s+|\\s+$|[\\t\\n\\r]', '', regex=True))  # 🛠️ 修复：标准化 SKU 值，去除首尾和中间空格\n"

if old_eboss in content:
    print("✅ 找到并修复了_eboss 函数中的 SKU 处理")
    content = content.replace(old_eboss, new_eboss)
else:
    print("⚠️  _eboss 函数的旧代码未找到，继续检查_miaoshou...")

# _read_miaoshou 中的同样修复
old_miaoshou = "        df = df.rename(columns={sku_col: '平台 SKU'})\n        df['平台 SKU'] = df['平台 SKU'].astype(str).str.strip().str.replace(r'[\\t\\n\\r]', '', regex=True)"
new_miaoshou = "        df = df.rename(columns={sku_col: '平台 SKU'})\n        df['平台 SKU'] = (df['平台 SKU']\n                         .astype(str)\n                         .str.strip()\n                         .str.replace(r'^\\s+|\\s+$|[\\t\\n\\r]', '', regex=True))  # 🛠️ 修复：标准化 SKU 值，去除首尾和中间空格\n"

if old_miaoshou in content:
    print("✅ 找到并修复了_miaoshou 函数中的 SKU 处理")
    content = content.replace(old_miaoshou, new_miaoshou)
else:
    print(f"⚠️ 旧代码未找到，检查实际内容...\n搜索：{repr(old_miaoshou[:100])}")

# 写回文件
with open('src/processor.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ 修复完成！")
