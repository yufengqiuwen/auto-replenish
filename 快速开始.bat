@echo off
chcp 65001 >nul
title 快速开始 - 自动化下载设置

echo ============================================================
echo          自动化下载功能 - 快速开始指南
echo ============================================================
echo.
echo 欢迎使用自动下载功能！本向导将帮助您完成所有设置。
echo.
pause

REM ==========================================
REM 步骤 1: 检查并激活 Conda 环境
REM ==========================================
echo.
echo [步骤 1/4] 检查 Conda 环境...
echo.

REM 检查 conda 是否可用
where conda >nul 2>&1
if %ERRORLEVEL% neq 0 (
    echo ❌ 错误：未找到 Conda
    echo 请先安装 Miniconda: https://docs.conda.io/en/latest/miniconda.html
    pause
    exit /b 1
)
echo ✅ Conda 已安装

REM 尝试激活 auto-replenish 环境
echo 正在激活 auto-replenish 环境...
call conda activate auto-replenish 2>nul
if %ERRORLEVEL% neq 0 (
    echo.
    echo ⚠️  环境 'auto-replenish' 不存在
    echo 正在创建环境（Python 3.10）...
    call conda create -n auto-replenish python=3.10 -y
    if %ERRORLEVEL% neq 0 (
        echo ❌ 创建环境失败
        pause
        exit /b 1
    )
    echo ✅ 环境创建成功
    call conda activate auto-replenish
) else (
    echo ✅ 环境已激活
)

REM 设置 Python 路径
set PYTHON_CMD=python.exe
if not exist "%PYTHON_CMD%" (
    echo ❌ 错误：找不到 Python 可执行文件
    pause
    exit /b 1
)
echo ✅ Python 路径：%PYTHON_CMD%
echo.

REM ==========================================
REM 步骤 2: 安装依赖库
REM ==========================================
echo [步骤 2/4] 安装依赖库...
echo.

echo 正在从 requirements.txt 安装依赖...
if exist "requirements.txt" (
    %PYTHON_CMD% -m pip install -r requirements.txt
    if %ERRORLEVEL% neq 0 (
        echo ⚠️  部分依赖安装失败，继续执行...
    )
) else (
    echo ⚠️  未找到 requirements.txt，尝试手动安装关键库...
    
    echo 正在安装 cryptography...
    %PYTHON_CMD% -m pip install cryptography
    
    echo 正在安装 playwright...
    %PYTHON_CMD% -m pip install playwright
    
    echo 正在安装 pandas...
    %PYTHON_CMD% -m pip install pandas
    
    echo 正在安装 openpyxl...
    %PYTHON_CMD% -m pip install openpyxl
    
    echo 正在安装 pyyaml...
    %PYTHON_CMD% -m pip install pyyaml
    
    echo 正在安装 xlrd...
    %PYTHON_CMD% -m pip install xlrd
)

echo.
echo 正在安装 Playwright 浏览器（Chromium）...
%PYTHON_CMD% -m playwright install chromium
if %ERRORLEVEL% neq 0 (
    echo ⚠️  Playwright 浏览器安装可能失败，可稍后手动运行：playwright install chromium
)

echo ✅ 依赖库安装完成
echo.

REM ==========================================
REM 步骤 3: 验证安装
REM ==========================================
echo [步骤 3/4] 验证安装...
echo.

echo 正在检查关键库...
%PYTHON_CMD% -c "import cryptography; import playwright; import pandas; import openpyxl" 2>nul
if %ERRORLEVEL% neq 0 (
    echo ⚠️  部分库未正确安装，但不影响继续设置
    echo 如需修复，请运行：pip install -r requirements.txt
) else (
    echo ✅ 所有关键库已正确安装
)
echo.

REM ==========================================
REM 步骤 4: 设置凭证
REM ==========================================
echo [步骤 4/4] 设置 ERP 登录凭证...
echo.

SET SETUP_NEEDED=0

REM 检查凭证是否已存在
if exist "%~dp0config\credentials.json" (
    echo 检测到已保存的凭证文件。
    echo.
    choice /c YN /m "是否重新设置凭证"
    if errorlevel 2 (
        REM 用户选择 N - 使用现有凭证，跳过
        echo.
        echo 使用现有凭证，跳过设置步骤。
        SET SETUP_NEEDED=0
    ) else (
        REM 用户选择 Y - 重新设置
        SET SETUP_NEEDED=1
    )
) else (
    REM 首次设置
    SET SETUP_NEEDED=1
)

REM 根据标志决定是否执行设置
if %SETUP_NEEDED% equ 1 (
    echo.
    echo 请输入您的 ERP 系统账号信息：
    echo.
    %PYTHON_CMD% src\credential_manager.py setup
    if %ERRORLEVEL% neq 0 (
        echo ❌ 凭证保存失败（错误代码：%ERRORLEVEL%）
        pause
        exit /b 1
    )
)

REM 最终检查凭证文件
if exist "%~dp0config\credentials.json" (
    echo ✅ 凭证已安全保存
) else (
    echo ⚠️  警告：凭证文件未找到，但 Python 脚本报告成功
    echo 请手动检查 config 目录
    pause
)

echo.
echo ============================================================
echo                    设置完成！
echo ============================================================
echo.
echo 恭喜！所有配置已完成。
echo.
echo 接下来您可以：
echo.
echo   1. 测试凭证是否正确
echo      运行：test_credentials.bat
echo.
echo   2. 开始自动下载数据
echo      运行：download_thai_data.bat
echo.
echo   3. 完整自动化流程（推荐）
echo      运行：一键启动.bat
echo      选择 "1. 完整流程：下载 - 处理 - Web 展示"
echo.
echo 详细说明请查看：README_自动化.md
echo 功能总结请查看：自动化功能完成总结.md
echo.
echo 提示：首次运行可能需要手动输入验证码（如果需要）
echo       浏览器会自动打开，如需验证码请手动输入
echo       后续运行将完全自动化
echo.
echo 按任意键继续...
pause >nul