@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ============================================================
echo 启动数据处理（带详细日志）
echo ============================================================
echo.
echo 日志将保存到 process.log 文件中
echo.

set PYTHONIOENCODING=utf-8
call conda activate auto-replenish

echo [1/4] 处理泰国数据...
D:\Users\Administrator\miniconda3\envs\auto-replenish\python.exe src\processor.py 泰国 > process.log 2>&1
if errorlevel 1 (
    echo [错误] 泰国数据处理失败！
    echo 请查看 process.log 了解详情
    pause
    exit /b 1
)
echo [✓] 泰国数据处理完成

echo [2/4] 处理马来西亚数据...
D:\Users\Administrator\miniconda3\envs\auto-replenish\python.exe src\processor.py 马来西亚 >> process.log 2>&1
if errorlevel 1 (
    echo [错误] 马来西亚数据处理失败！
    echo 请查看 process.log 了解详情
    pause
    exit /b 1
)
echo [✓] 马来西亚数据处理完成

echo [3/4] 启动 Web 服务...
start cmd /k "call start_web.bat"
echo [✓] Web 服务已启动

echo.
echo ============================================================
echo 数据处理完成！
echo 日志文件: process.log
echo ============================================================
pause
