#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
妙手 ERP 数据下载 - 最简单版本
功能：打开浏览器到下载页面，你手工点击导出
"""

import webbrowser
import time
from pathlib import Path
import sys

print('='*70)
print('妙手 ERP 数据下载助手')
print('='*70)
print()
print('即将在默认浏览器中打开妙手 ERP 下载页面')
print()
print('请在浏览器中:')
print('1. 确认已登录 (如果未登录请手工登录)')
print('2. 设置筛选条件:')
print('   - 时间：近 30 天')
print('   - 平台：全部')
print('   - 店铺：Thailand Shop 1')
print('   - 维度：按 SKU')
print('3. 点击"导出 Excel"按钮')
print()
print('文件将自动下载到：downloads\\Thai\\')
print('然后手工重命名为：1-妙手泰国.xlsx')
print()
print('='*70)
print()

# 打开浏览器
webbrowser.open('https://erp.91miaoshou.com/stat/item/sale')

print('浏览器已打开!')
print()
print('完成！')
