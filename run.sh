#!/bin/bash
# Auto-Replenish Web Application - Startup Script
# 自动补货 Web 应用启动脚本

set -e  # 错误时立即停止

cd ~/work/auto-replenish

# 激活 conda 环境
echo "🔧 检查并确保 conda 环境已激活..."
source ~/miniconda3/etc/profile.d/conda.sh
if ! conda run -n auto-replenish --help > /dev/null 2>&1; then
    echo "❌ 错误：auto-replenish conda 环境不存在"
    echo "请先运行：conda create -n auto-replenish python=3.10"
    exit 1
fi

# 先激活环境再操作
conda activate auto-replenish

echo ""
echo "📊 正在生成采购需求数据..."
python src/processor.py || {
    echo "❌ 数据处理失败，请检查:"
    echo "   1. conda 环境 auto-replenish"
    echo "   2. downloads 目录下的数据文件"
    echo "   3. python 依赖包"
    exit 1
}

# 处理端口占用情况 - 先终止旧进程再启动
cd output
echo ""
echo "📍 检查端口 8080..."
if lsof -i :8080 > /dev/null 2>&1; then
    echo "⚠️ 警告：端口 8080 已被占用！"
    echo "正在清理旧的 http.server 进程..."
    pkill -f "http.server" || { 
        # 如果 pkill 失败，使用另一种方法
        ps aux | grep 'python.*8080' | grep -v grep | awk '{print $2}' | xargs kill -9 2>/dev/null || true
        echo "✅ 尝试使用 ps+kill 清理进程"
    }
    
    # 等待进程彻底退出
    sleep 2
    
    # 再次检查并强制终止
    if lsof -i :8080 > /dev/null 2>&1; then
        echo "💣 仍有进程占用端口，强杀中..."
        fuser -k 8080/tcp 2>/dev/null || true
        sleep 3
    fi
    
    echo "✅ 端口已清理完成"
else
    echo "✨ 端口 8080 空闲，准备启动服务..."
fi

# 启动简单 HTTP 服务器（在后台）- 监听所有网络接口
# 使用 0.0.0.0 允许局域网内其他设备访问
echo "🚀 启动 Web 服务器于 8080 端口..."
nohup python -m http.server 8080 --bind 0.0.0.0 > /tmp/webserver.log 2>&1 &

# 验证服务是否正常启动
sleep 2
if ! lsof -i :8080 > /dev/null 2>&1; then
    echo "❌ 服务启动失败，检查日志：cat /tmp/webserver.log"
    exit 1
fi

echo ""
echo "=================================="
echo "✅ Web 服务器启动成功！"
echo "=================================="
echo ""
echo "🌐 访问地址："
echo "   本机: http://localhost:8080"
echo ""
echo "📍 局域网其他设备访问："
echo "   1. 在Windows上以管理员身份运行: setup_portproxy.bat"
echo "   2. 然后访问: http://192.168.1.4:8080"
echo ""
echo "🔧 如果端口转发已配置，直接访问上述地址即可"
echo "=================================="
echo ""
echo "💡 使用说明："
echo "   === 端口占用处理 ==="
echo "   1. ⚠️ 关闭页面后重新启动如出现'地址已占用'"
echo "   2. 🛑 请运行：pkill -f 'http.server'"
echo "   3. 💣 紧急情况：pkill -9 -f 'http.server' (强制终止)"
echo "   4. 📍 查看占用进程：ps aux | grep 'http.server'"
echo ""
echo "   === 其他说明 ==="
echo "   • 数据文件位置：output/泰国采购需求.json、output/马来西亚采购需求.json"
echo "   • 刷新浏览器可重新加载最新数据"
echo "   • 如需更新数据，请重新运行 ./run.sh"
echo ""

# 输出当前日期时间
echo "🕐 启动时间：$(date "+%Y-%m-%d %H:%M:%S")"
