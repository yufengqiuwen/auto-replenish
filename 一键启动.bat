@echo off
chcp 65001 >nul
title 项目启动器

set PYTHONIOENCODING=utf-8
cd /d "%~dp0"

echo ================================================================
echo                    项目启动器
echo ================================================================
echo.
echo 请选择要执行的操作：
echo.
echo 1. 完整流程：下载 - 处理泰国马来西亚 - Web 展示
echo 2. 仅处理数据（泰国 + 马来西亚）+ Web 展示
echo 3. 仅下载数据
echo 4. 仅启动 Web 服务
echo 5. 退出
echo.
echo ================================================================
echo.

set /p choice=请输入选项 (1-5): 

if "%choice%"=="1" goto full_process
if "%choice%"=="2" goto process_only
if "%choice%"=="3" goto download_only
if "%choice%"=="4" goto web_only
if "%choice%"=="5" goto end
goto menu_error

:full_process
echo.
echo [选项 1] 完整流程：下载 - 处理 - Web 展示
echo ================================================================
echo.
echo 即将执行:
echo   1. 从妙手 ERP 下载泰国数据（自动）
echo   2. 处理泰国数据
echo   3. 处理马来西亚数据
echo   4. 启动 Web 服务展示结果
echo.
echo 注意：请确保已在浏览器中登录妙手 ERP
echo.
pause

REM 步骤 1: 下载数据
echo.
echo ==========================================
echo    步骤 1: 下载妙手 ERP 数据
echo ==========================================
python src\download_miaoshou_simple.py
if errorlevel 1 (
    echo.
    echo [警告] 下载失败或取消
    choice /c YN /m "是否继续处理现有数据"
    if errorlevel 2 goto end
)

REM 步骤 2: 处理泰国数据
echo.
echo ==========================================
echo    步骤 2: 处理泰国数据
echo ==========================================
call "%~dp0process_thai.bat"
if errorlevel 1 (
    echo.
    echo [错误] 泰国数据处理失败，流程中止
    pause
    goto end
)

REM 步骤 3: 处理马来西亚数据
echo.
echo ==========================================
echo    步骤 3: 处理马来西亚数据
echo ==========================================
call "%~dp0process_malaysian.bat"
if errorlevel 1 (
    echo.
    echo [错误] 马来西亚数据处理失败，流程中止
    pause
    goto end
)

REM 步骤 4: 启动 Web 服务
echo.
echo ==========================================
echo    步骤 4: 启动 Web 服务
echo ==========================================
echo.
echo [*] 正在启动 Web 服务，浏览器访问：http://localhost:8080
echo [*] 按 Ctrl+C 停止服务
echo.
cd output
python -m http.server 8080
cd ..
goto end

:process_only
echo.
echo [选项 2] 仅处理数据 + Web 展示
echo ================================================================
echo.
echo 即将执行:
echo   1. 处理泰国数据
echo   2. 处理马来西亚数据
echo   3. 启动 Web 服务展示结果
echo.
pause

REM 处理泰国数据
echo.
echo ==========================================
echo    处理泰国数据
echo ==========================================
call "%~dp0process_thai.bat"
if errorlevel 1 (
    echo.
    echo [错误] 泰国数据处理失败，流程中止
    pause
    goto end
)

REM 处理马来西亚数据
echo.
echo ==========================================
echo    处理马来西亚数据
echo ==========================================
call "%~dp0process_malaysian.bat"
if errorlevel 1 (
    echo.
    echo [错误] 马来西亚数据处理失败，流程中止
    pause
    goto end
)

REM 启动 Web 服务
echo.
echo ==========================================
echo    启动 Web 服务
echo ==========================================
echo.
echo [*] 正在启动 Web 服务，浏览器访问：http://localhost:8080
echo [*] 按 Ctrl+C 停止服务
echo.
cd output
python -m http.server 8080
cd ..
goto end

:download_only
echo.
echo [选项 3] 仅下载数据
echo ================================================================
echo.
echo 即将执行:
echo   1. 从妙手 ERP 下载泰国数据
echo.
echo 注意：请确保已在浏览器中登录妙手 ERP
echo.
pause
python src\download_miaoshou_simple.py
if errorlevel 1 (
    echo.
    echo [提示] 下载未完成，你也可以手工下载文件到 downloads/Thai 目录
    pause
)
goto end

:web_only
echo.
echo [选项 4] 仅启动 Web 服务
echo ================================================================
echo.
echo 即将启动 Web 服务...
echo.
pause
call start_web.bat
goto end

:menu_error
echo.
echo [错误] 无效的选项，请输入 1-5 之间的数字
echo.
pause

:end
echo.
echo ================================================================
echo 操作完成
echo ================================================================
echo.
pause
