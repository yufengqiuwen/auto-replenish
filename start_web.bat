@echo off
chcp 65001 >nul
REM Start Web Server for viewing results
cd /d "%~dp0"

echo ==========================================
echo    启动 Web 查看界面
echo ==========================================
echo.
echo [*] 启动 HTTP 服务器于端口 8080...
echo [*] 浏览器访问：http://localhost:8080
echo [*] 按 Ctrl+C 停止服务
echo [*] 提示：打开后可以切换到其他终端继续使用
echo.

cd output
python -m http.server 8080

pause
