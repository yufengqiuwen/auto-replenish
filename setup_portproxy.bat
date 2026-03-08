@echo off
chcp 65001 >nul
echo ======================================
echo  WSL 端口转发配置工具
echo ======================================
echo.

:: 检查管理员权限
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo ❌ 请以管理员身份运行此脚本！
    echo 右键点击脚本，选择"以管理员身份运行"
    pause
    exit /b 1
)

echo 🔧 配置 WSL 端口转发...
echo.

:: 删除旧的端口转发规则（如果存在）
netsh interface portproxy delete v4tov4 listenport=8080 listenaddress=0.0.0.0 2>nul

:: 添加新的端口转发规则
:: 将 Windows 所有网卡的 8080 端口转发到 WSL 的 8080 端口
netsh interface portproxy add v4tov4 listenport=8080 listenaddress=0.0.0.0 connectport=8080 connectaddress=127.0.0.1

echo ✅ 端口转发配置完成！
echo.
echo 📍 配置信息：
echo    监听地址: 0.0.0.0:8080 (所有网卡)
echo    转发到: 127.0.0.1:8080 (WSL)
echo.
echo 🌐 局域网访问地址：
echo    http://192.168.1.4:8080  (本机IP)
echo.
echo 💡 查看当前端口转发规则：
echo    netsh interface portproxy show all
echo.
echo 🛑 删除端口转发规则：
echo    netsh interface portproxy delete v4tov4 listenport=8080 listenaddress=0.0.0.0
echo.
pause
