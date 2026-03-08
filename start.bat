@echo off
chcp 65001 >nul
REM Auto-Replenish - Integrated Startup Script
REM 电商自动化补货工具 - 一体化启动脚本

setlocal enabledelayedexpansion

REM 获取当前目录
cd /d "%~dp0"

echo ==========================================
echo    电商自动化补货工具
echo    Auto-Replenish System
echo ==========================================
echo.

REM 检查 conda 是否存在
where conda >nul 2>nul
if %errorlevel% neq 0 (
    echo [错误] 未找到 conda，请先安装 Miniconda
    echo 下载地址：https://docs.conda.io/en/latest/miniconda.html
    pause
    exit /b 1
)

echo [*] 激活 conda 环境...
call conda activate auto-replenish
if %errorlevel% neq 0 (
    echo [错误] auto-replenish conda 环境不存在
    echo 请先运行：conda create -n auto-replenish python=3.10
    pause
    exit /b 1
)

echo [*] conda 环境已激活
echo.

REM 设置 Python 路径
set PYTHON_CMD=D:\Users\Administrator\miniconda3\envs\auto-replenish\python.exe

REM 选择处理模式
echo ==========================================
echo 请选择要处理的数据：
echo   1. 仅泰国
echo   2. 仅马来西亚
echo   3. 全部处理（推荐）
echo ==========================================
set /p mode_choice="请输入选项 (1/2/3): "

echo.
echo ==========================================
echo 开始处理数据...
echo ==========================================
echo.

if "%mode_choice%"=="1" (
    echo [处理] 泰国数据...
    set PYTHONIOENCODING=utf-8
    %PYTHON_CMD% src\processor.py 泰国
    if !errorlevel! neq 0 (
        echo [错误] 泰国数据处理失败
        pause
        exit /b 1
    )
    set has_thai=1
    set has_malaysian=0
) else if "%mode_choice%"=="2" (
    echo [处理] 马来西亚数据...
    set PYTHONIOENCODING=utf-8
    %PYTHON_CMD% src\processor.py 马来西亚
    if !errorlevel! neq 0 (
        echo [错误] 马来西亚数据处理失败
        pause
        exit /b 1
    )
    set has_thai=0
    set has_malaysian=1
) else if "%mode_choice%"=="3" (
    echo [处理] 泰国数据...
    set PYTHONIOENCODING=utf-8
    %PYTHON_CMD% src\processor.py 泰国
    if !errorlevel! equ 0 (
        set has_thai=1
    ) else (
        echo [警告] 泰国数据处理失败，继续处理马来西亚
        set has_thai=0
    )
    
    echo.
    echo [处理] 马来西亚数据...
    %PYTHON_CMD% src\processor.py 马来西亚
    if !errorlevel! equ 0 (
        set has_malaysian=1
    ) else (
        echo [警告] 马来西亚数据处理失败
        set has_malaysian=0
    )
) else (
    echo [错误] 无效的选项
    pause
    exit /b 1
)

echo.
echo ==========================================
echo 数据处理完成！
echo ==========================================
echo.

REM 检查 output 目录
if not exist "output" (
    echo [错误] output 目录不存在
    pause
    exit /b 1
)

REM 生成 index.html（如果不存在）
if not exist "output\index.html" (
    echo [*] 创建 Web 界面...
    REM 从上级目录复制 index.html
    if exist "output\index_backup.html" (
        copy "output\index_backup.html" "output\index.html" >nul
        echo [*] 已创建 index.html
    )
)

REM 启动 Web 服务器
echo ==========================================
echo 正在启动 Web 服务器...
echo ==========================================
echo.
echo [*] 服务地址：http://localhost:8080
echo [*] 提示：
echo     - 在浏览器打开上述地址
echo     - 可以在页面中切换国家/地区查看数据
echo     - 按 Ctrl+C 停止服务
echo     - 最小化窗口可让服务在后台运行
echo.
echo [*] 初始化 Web 服务器，请稍候...
echo.

cd output
%PYTHON_CMD% -m http.server 8080

pause
