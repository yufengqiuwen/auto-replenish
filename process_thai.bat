@echo off
chcp 65001 >nul
cd /d "%~dp0"

set PYTHONIOENCODING=utf-8
call conda activate auto-replenish

python src\processor.py 泰国
if errorlevel 1 (
    echo.
    echo [错误] 泰国数据处理失败！
    echo 请检查：
    echo   1. 数据文件是否存在且格式正确
    echo   2. Excel 文件中的列名是否符合要求
    echo   3. 查看上方错误信息了解具体原因
    echo.
    pause
    exit /b 1
)
