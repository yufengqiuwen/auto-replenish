# 电商商品自动化补货工具

## 项目说明

本工具用于自动化处理泰国和马来西亚电商销售数据，生成采购需求统计表。

## 🚀 快速开始（Windows）

### 一键启动（推荐）

双击运行 `一键启动.bat`

自动完成：
1. ✅ 处理泰国数据（妙手 + EBOSS）→ 121 SKU
2. ✅ 处理马来西亚数据（妙手）→ 97 SKU  
3. ✅ 启动 Web 服务器

访问地址：**http://localhost:8080**

### Web 界面功能

- 🌍 **国家切换**：泰国 ⇄ 马来西亚
- 🔍 **搜索过滤**：按 SKU/名称搜索，按采购需求过滤
- 📝 **在线编辑**：采购数量、价格、是否敏货
- 💰 **实时计算**：自动汇总采购金额
- 📥 **导出功能**：Excel、备货单

---

## 目录结构

```
auto-replenish/
├── config/
│   └── config.yaml              # 配置文件
├── downloads/                   # 输入数据文件
│   ├── Thai/                  # 泰国数据
│   │   ├── 1-妙手泰国.xlsx     # 妙手销售数据
│   │   ├── 1-EBOSS泰国.xls     # EasyBoss 销售数据
│   │   ├── 3-商品SKU-平台SKU对照表.xlsx
│   │   ├── 4-库存表.xlsx
│   │   └── 5-采购补充信息表.xlsx
│   └── Malaysian/             # 马来西亚数据
│       ├── 1-妙手马来西亚.xlsx
│       ├── 3-商品SKU-平台SKU对照表.xlsx
│       ├── 4-库存表.xlsx
│       └── 5-采购补充信息表.xlsx
├── output/                      # 输出结果
│   ├── 泰国采购需求统计表.xlsx
│   ├── 马来西亚采购需求统计表.xlsx
│   ├── 泰国采购需求.json       # Web 数据源
│   ├── 马来西亚采购需求.json
│   └── index.html              # Web 查看界面
├── src/
│   ├── crawler.py              # 数据采集脚本
│   └── processor.py            # 数据处理脚本
├── 一键启动.bat                 # Windows 一键启动
├── process_thai.bat            # 仅处理泰国
├── process_malaysian.bat       # 仅处理马来西亚
├── start_web.bat               # 仅启动 Web
├── requirements.txt
└── README.md
```

---

## 📋 Windows 使用说明

### 方法 1：一键启动（推荐）

双击 `一键启动.bat`，自动完成所有操作。

### 方法 2：分步操作

**处理单个国家：**
- 泰国：双击 `process_thai.bat`
- 马来西亚：双击 `process_malaysian.bat`

**仅查看 Web：**
- 双击 `start_web.bat`

### 方法 3：命令行

```cmd
cd d:\BaiduSyncdisk\my-ecommerce\auto-replenish
call conda activate auto-replenish

REM 处理泰国
set PYTHONIOENCODING=utf-8
D:\Users\Administrator\miniconda3\envs\auto-replenish\python.exe src\processor.py 泰国

REM 处理马来西亚
D:\Users\Administrator\miniconda3\envs\auto-replenish\python.exe src\processor.py 马来西亚

REM 启动 Web
cd output
D:\Users\Administrator\miniconda3\envs\auto-replenish\python.exe -m http.server 8080
```

---

## 📄 详细文档

- **快速开始.txt** - 快速参考指南
- **WINDOWS_SETUP.md** - Windows 详细部署指南
- **项目迁移总结.md** - 迁移报告和技术细节
- **使用说明.txt** - 桌面便签卡片

---

## Linux/WSL 使用说明

## Linux/WSL 使用说明

### 输入文件说明

#### 1. 销售数据（手工下载）
- **1-妙手泰国.xlsx**：从妙手 ERP 导出，近30天销售数据
- **1-EBOSS泰国.xls**：从 EasyBoss 导出，近30天销售数据

### 2. 对照表（从海外仓下载）
- **3-商品SKU-平台SKU对照表.xlsx**：平台SKU、商品SKU、中文名称
- **4-库存表.xlsx**：商品SKU、可用库存、在途库存
- **5-采购补充信息表.xlsx**：平台SKU、中文规格、单价、是否敏货

## 使用步骤

### 第一步：准备数据文件

将所有输入文件放入 `downloads/` 目录：
```bash
cd ~/work/auto-replenish/downloads
# 放入以下文件：
# - 1-妙手泰国.xlsx
# - 1-EBOSS泰国.xls
# - 3-商品SKU-平台SKU对照表.xlsx
# - 4-库存表.xlsx
# - 5-采购补充信息表.xlsx
```

### 第二步：运行数据处理

```bash
cd ~/work/auto-replenish
./run.sh
```

或手动执行：
```bash
cd ~/work/auto-replenish
source ~/miniconda3/etc/profile.d/conda.sh
conda activate auto-replenish
python src/processor.py
```

### 第三步：查看结果

**方式1：Web界面（推荐）**
```bash
cd ~/work/auto-replenish/output
python -m http.server 8080
```
然后在浏览器打开：`http://localhost:8080`

**方式2：Excel文件**
直接打开 `output/2-泰国采购需求统计表.xlsx`

## 计算逻辑说明

| 字段 | 计算方式 |
|------|----------|
| 有效销量（妙手） | 直接取"有效销量"列 |
| 有效销量（EBOSS） | `销量 - 退款数量` |
| 库存合计 | `可用库存 + 在途库存` |
| 缺货测算 | `有效销量 × 2 - 库存合计` |
| 采购建议 | 缺货测算 > 0 ? 缺货测算 : 0 |
| 采购价格 | `单价 × 采购` |

## Web界面功能

1. **数据展示**：完整展示所有SKU的采购需求
2. **字段说明**：顶部有详细的计算逻辑说明
3. **搜索过滤**：支持按SKU、名称搜索，按采购需求过滤
4. **可编辑采购**："采购"列可手工修改，默认为采购建议
5. **实时计算**：修改采购数量后自动更新采购价格
6. **导出Excel**：支持导出编辑后的结果

## 程序退出方式

### 1. 数据处理脚本（processor.py）
- 正常执行完毕会自动退出
- 如需强制退出：`Ctrl + C`

### 2. Web服务器（http.server）
- **前台运行**：在终端按 `Ctrl + C` 停止
- **后台运行**：使用 `pkill` 命令停止

```bash
# 查看Python http.server进程
ps aux | grep "http.server"

# 停止后台运行的Web服务器
pkill -f "http.server 8080"
```

### 3. 一键停止所有相关进程
```bash
pkill -f "python src/processor.py"
pkill -f "http.server"
```

## 常见问题

### Q: 平台SKU匹配失败？
A: 检查对照表中是否有对应的SKU，注意大小写不敏感但空格敏感。

### Q: 中文显示方框？
A: WSL缺少中文字体，已安装文泉驿和Noto CJK字体，如仍有问题请重启终端。

### Q: 采购价格计算不正确？
A: 确保5-采购补充信息表中有"单价"列，且为数字格式。

### Q: 如何添加马来西亚站点？
A: 按同样格式准备文件：
- `1-妙手马来西亚.xlsx`
- `1-EBOSS马来西亚.xls`
- `3-商品SKU-平台SKU对照表-马来西亚.xlsx`
- ...

然后修改 `config/config.yaml` 添加马来西亚配置。

## 后续优化计划

- [ ] 支持马来西亚等其他站点
- [ ] 自动化数据采集（解决Chromium下载限制）
- [ ] 数据校验和异常提示
- [ ] 历史数据对比分析
