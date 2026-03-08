@echo off
chcp 65001 >nul
cd /d "%~dp0"

set PYTHONIOENCODING=utf-8
call conda activate auto-replenish

python src\processor.py 马来西亚
