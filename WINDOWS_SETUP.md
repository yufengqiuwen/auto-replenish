# Windows 本地部署指南

## 项目说明

本工具用于自动化处理电商销售数据，生成采购需求统计表。支持泰国和马来西亚两个站点。

## 环境要求

- Windows 10/11
- Miniconda (已安装)
- Python 3.10 (通过 conda 自动安装)

## 快速开始

### 方法 1：一键启动（推荐）

双击运行 `一键启动.bat`

自动完成：
1. 处理泰国数据
2. 处理马来西亚数据
3. 启动 Web 服务器

然后在浏览器打开：http://localhost:8080

**Web 界面功能：**
- 🌍 国家/地区切换按钮（泰国/马来西亚）
- 🔍 搜索 SKU 或商品名称
- 📊 按采购需求过滤
- 📝 可编辑采购数量、价格、是否敏货
- 💰 实时计算采购金额
- 📥 导出 Excel 和备货单

### 方法 2：分步操作

#### 单独处理数据

- **process_thai.bat** - 处理泰国数据
- **process_malaysian.bat** - 处理马来西亚数据

#### 仅启动 Web 服务

- **start_web.bat** - 启动 Web 服务器（不处理数据）

### 方法 3：命令行模式

```cmd
cd d:\BaiduSyncdisk\my-ecommerce\auto-replenish

REM 激活环境
call conda activate auto-replenish

REM 处理泰国数据
set PYTHONIOENCODING=utf-8
D:\Users\Administrator\miniconda3\envs\auto-replenish\python.exe src\processor.py 泰国

REM 处理马来西亚数据
D:\Users\Administrator\miniconda3\envs\auto-replenish\python.exe src\processor.py 马来西亚

REM 启动 Web 服务
cd output
D:\Users\Administrator\miniconda3\envs\auto-replenish\python.exe -m http.server 8080
```

## 目录结构

```
auto-replenish/
├── config/                  # 配置文件
├── downloads/              # 输入数据文件
│   ├── Thai/              # 泰国数据
│   │   ├── 1-妙手泰国.xlsx
│   │   ├── 1-EBOSS泰国.xls
│   │   ├── 3-商品SKU-平台SKU对照表.xlsx
│   │   ├── 4-库存表.xlsx
│   │   └── 5-采购补充信息表.xlsx
│   └── Malaysian/         # 马来西亚数据
│       ├── 1-妙手马来西亚.xlsx
│       ├── 3-商品SKU-平台SKU对照表.xlsx
│       ├── 4-库存表.xlsx
│       └── 5-采购补充信息表.xlsx
├── output/                # 输出结果
│   ├── 泰国采购需求统计表.xlsx
│   ├── 马来西亚采购需求统计表.xlsx
│   ├── index.html        # Web 查看界面
│   └── *.json            # Web 数据源
├── src/
│   └── processor.py      # 数据处理脚本
├── 一键启动.bat          # 一键启动脚本（处理数据 +Web 服务）
├── process_thai.bat      # 处理泰国数据脚本
├── process_malaysian.bat # 处理马来西亚数据脚本
├── start_web.bat         # 启动 Web 服务脚本
├── start.bat             # 交互式启动脚本
├── 快速开始.txt          # 快速参考指南
└── WINDOWS_SETUP.md      # 本文件
```

## 使用步骤

### 第一步：准备数据文件

#### 马来西亚数据（当前已有部分文件）

将以下文件放入 `downloads/Malaysian/` 目录：

1. **1-妙手马来西亚.xlsx** - 从妙手 ERP 导出近 30 天销售数据 ✅ (已有)
2. **3-商品SKU-平台SKU对照表.xlsx** - 从海外仓下载 ✅ (已有)
3. **4-库存表.xlsx** - 从海外仓下载 ✅ (已有)
4. **5-采购补充信息表.xlsx** - 包含单价、是否敏货等信息 ✅ (已有)

#### 泰国数据（已全部补齐）

将以下文件放入 `downloads/Thai/` 目录：

1. **1-妙手泰国.xlsx** - 从妙手 ERP 导出 ✅ (已有)
2. **1-EBOSS泰国.xls** - 从 EasyBoss 导出 ✅ (已有)
3. **3-商品SKU-平台SKU对照表.xlsx** ✅ (已有)
4. **4-库存表.xlsx** ✅ (已有)
5. **5-采购补充信息表.xlsx** - 包含单价、是否敏货等信息 ✅ (已有)

### 第二步：运行数据处理

#### 方法 1：双击批处理文件（推荐）

- 处理马来西亚：双击 `process_malaysian.bat`
- 处理泰国：双击 `process_thai.bat`

#### 方法 2：使用命令行

```cmd
cd d:\BaiduSyncdisk\my-ecommerce\auto-replenish

REM 激活环境
call conda activate auto-replenish

REM 处理马来西亚数据
D:\Users\Administrator\miniconda3\envs\auto-replenish\python.exe src\processor.py 马来西亚

REM 处理泰国数据
D:\Users\Administrator\miniconda3\envs\auto-replenish\python.exe src\processor.py 泰国
```

### 第三步：查看结果

#### 方式 1：Web 界面（推荐）

1. 双击 `start_web.bat`
2. 浏览器打开：http://localhost:8080

Web 界面功能：
- 数据表格展示
- 按 SKU/名称搜索
- 按采购需求过滤
- 可编辑采购数量
- 实时计算采购价格
- 导出 Excel

#### 方式 2：直接打开 Excel

- `output\泰国采购需求统计表.xlsx`
- `output\马来西亚采购需求统计表.xlsx`

## 计算逻辑

| 字段 | 计算方式 |
|------|----------|
| 有效销量（妙手） | 直接取"有效销量"列 |
| 有效销量（EBOSS） | 销量 - 退款数量 |
| 库存合计 | 可用库存 + 在途库存 |
| 缺货测算 | 有效销量 × 2 - 库存合计 |
| 采购建议 | max(0, 缺货测算) |
| 采购价格 | 单价 × 采购数量 |

## 常见问题

### Q: 找不到 conda 环境？
A: 确保已运行环境创建命令：
```cmd
conda create -n auto-replenish python=3.10 -y
```

### Q: 数据处理失败？
A: 检查以下几点：
1. 确认数据文件在正确的目录
2. 确认文件名完全匹配（包括扩展名）
3. 查看错误信息，可能是文件格式问题

### Q: 端口 8080 被占用？
A: 停止之前的服务：
```cmd
taskkill /F /IM python.exe
```
或使用其他端口：
```cmd
python -m http.server 8081
```

### Q: 中文显示乱码？
A: 批处理文件已设置 UTF-8 编码，如仍有问题请：
1. 确保系统区域设置支持中文
2. 使用 Windows Terminal 或 PowerShell

### Q: 如何停止 Web 服务器？
A: 在运行服务器的终端窗口按 `Ctrl+C`

## 管理命令

### 激活环境
```cmd
call conda activate auto-replenish
```

### 退出环境
```cmd
conda deactivate
```

### 查看环境列表
```cmd
conda env list
```

### 更新依赖包
```cmd
call conda activate auto-replenish
pip install --upgrade pandas openpyxl xlrd pyyaml
```

### 删除环境
```cmd
conda remove -n auto-replenish --all
```

## 数据文件说明

### 妙手 ERP 导出数据

从妙手 ERP 导出近 30 天销售数据，包含：
- 平台SKU
- 有效销量/有效订单量
- 商品名称等

### EBOSS 导出数据

从 EasyBoss 导出近 30 天销售数据，包含：
- 平台SKU
- 销量
- 退款数量
- 商品名称等

### 海外仓数据文件

1. **SKU对照表**：平台SKU、商品SKU、中文名称
2. **库存表**：商品SKU、可用库存、在途库存
3. **补充信息表**：平台SKU、单价、是否敏货、中文规格

## 技术支持

如有问题，请检查：
1. Python 版本是否为 3.10
2. 依赖包是否正确安装
3. 数据文件格式是否正确
4. 文件路径是否包含特殊字符

## 更新日志

- 2026-03-06: 完成 Windows 本地化部署
  - 创建 conda 虚拟环境
  - 修复 UTF-8 编码问题
  - 添加批处理脚本
  - 支持多国家数据处理
