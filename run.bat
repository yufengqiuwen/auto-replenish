@echo off
chcp 65001 >nul
REM Auto-Replenish Web Application - Windows Startup Script
REM 自动补货 Web 应用启动脚本 (Windows 版本)

setlocal enabledelayedexpansion

REM 获取当前目录
cd /d "%~dp0"

echo ==========================================
echo    电商自动化补货工具 - Windows 版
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
echo ==========================================
echo 请选择要处理的国家/地区：
echo   1. 泰国
echo   2. 马来西亚
echo   3. 全部处理
echo ==========================================
set /p country_choice="请输入选项 (1/2/3): "

if "%country_choice%"=="1" (
    set country=泰国
    echo.
    echo [开始] 处理泰国数据...
    python src\processor.py 泰国
    if !errorlevel! neq 0 (
        echo [错误] 泰国数据处理失败
        pause
        exit /b 1
    )
) else if "%country_choice%"=="2" (
    set country=马来西亚
    echo.
    echo [开始] 处理马来西亚数据...
    python src\processor.py 马来西亚
    if !errorlevel! neq 0 (
        echo [错误] 马来西亚数据处理失败
        pause
        exit /b 1
    )
) else if "%country_choice%"=="3" (
    echo.
    echo [开始] 处理泰国数据...
    python src\processor.py 泰国
    if !errorlevel! neq 0 (
        echo [警告] 泰国数据处理失败，继续处理马来西亚
    )
    
    echo.
    echo [开始] 处理马来西亚数据...
    python src\processor.py 马来西亚
    if !errorlevel! neq 0 (
        echo [警告] 马来西亚数据处理失败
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

REM 启动 Web 服务器
echo [*] 启动 Web 服务器...
echo [*] 按 Ctrl+C 可停止服务
echo.

cd output
python -m http.server 8080

pause
