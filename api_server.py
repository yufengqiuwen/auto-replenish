#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API 服务器 - 支持数据刷新和静态文件服务
基于 http.server，端口 8080
"""

import http.server
import socketserver
import json
import subprocess
import os
import sys
from pathlib import Path
from urllib.parse import urlparse, parse_qs
import io

# Fix Windows console encoding issues
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

PORT = 8080
WORK_DIR = Path(__file__).parent.absolute()
PYTHON_BIN = "python.exe"

class ReplenishAPIHandler(http.server.BaseHTTPRequestHandler):
    """自定义 Handler，同时支持 API 和静态文件"""
    
    def send_cors_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()
    
    def do_GET(self):
        parsed_path = urlparse(self.path)
        path = parsed_path.path
        
        if path == '/api/refresh':
            # 使用 unquote 处理 URL 编码的中文字符
            from urllib.parse import unquote
            query = parse_qs(parsed_path.query, keep_blank_values=True)
            country = query.get('country', ['泰国'])[0]
            country = unquote(country)  # 解码 URL 编码的字符
            self.handle_refresh(country)
        elif path == '/api/status':
            self.handle_status()
        else:
            # 提供静态文件服务
            self.serve_static_file()
    
    def do_POST(self):
        """处理 POST 请求"""
        try:
            parsed_path = urlparse(self.path)
            path = parsed_path.path
            
            print(f"[POST] 收到请求：{path}")
            
            if path == '/api/refresh':
                content_length = int(self.headers.get('Content-Length', 0))
                # 使用 errors='replace' 处理可能的编码问题
                post_data = self.rfile.read(content_length).decode('utf-8', errors='replace')
                
                print(f"[POST] 请求数据：{post_data[:100]}")
                
                try:
                    data = json.loads(post_data)
                    country = data.get('country', '泰国')
                    print(f"[POST] 处理国家：{country}")
                    self.handle_refresh(country)
                except json.JSONDecodeError as e:
                    print(f"[POST] JSON 解析错误：{e}")
                    self.send_response(400)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    error_response = {"success": False, "message": "Invalid JSON"}
                    self.wfile.write(json.dumps(error_response, ensure_ascii=False).encode())
            else:
                print(f"[POST] 路径不存在：{path}")
                self.send_error(404, "Not Found")
        except Exception as e:
            print(f"[POST] 未捕获的错误：{e}")
            import traceback
            traceback.print_exc()
            try:
                self.send_response(500)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                error_response = {"success": False, "message": f"Server error: {str(e)}"}
                self.wfile.write(json.dumps(error_response, ensure_ascii=False).encode())
            except:
                pass
    
    def serve_static_file(self):
        """提供静态文件服务（从 output 目录）"""
        from urllib.parse import unquote
        
        # 移除查询字符串并解码 URL
        parsed_path = urlparse(self.path)
        file_path = parsed_path.path.lstrip('/')
        
        # URL 解码（处理中文文件名）
        file_path = unquote(file_path)
        
        # 默认访问 index.html
        if not file_path or file_path == '/':
            file_path = 'index.html'
        
        # 构建完整路径
        full_path = WORK_DIR / "output" / file_path
        
        # 检查文件是否存在
        if not full_path.exists():
            print(f"[404] 文件不存在：{file_path} -> {full_path}")
            self.send_error(404, f"File not found: {file_path}")
            return
        
        print(f"[200] 提供文件：{file_path}")
        
        # 确定内容类型
        content_type = 'text/html'
        if file_path.endswith('.js'):
            content_type = 'application/javascript'
        elif file_path.endswith('.css'):
            content_type = 'text/css'
        elif file_path.endswith('.json'):
            content_type = 'application/json'
        elif file_path.endswith('.png'):
            content_type = 'image/png'
        elif file_path.endswith('.jpg') or file_path.endswith('.jpeg'):
            content_type = 'image/jpeg'
        elif file_path.endswith('.gif'):
            content_type = 'image/gif'
        elif file_path.endswith('.ico'):
            content_type = 'image/x-icon'
        
        # 发送文件
        try:
            with open(full_path, 'rb') as f:
                content = f.read()
            
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', len(content))
            self.send_cors_headers()
            self.end_headers()
            self.wfile.write(content)
        except Exception as e:
            self.send_error(500, str(e))
    
    def handle_status(self):
        """返回服务器状态"""
        response = {
            "success": True,
            "message": "API 服务器运行正常",
            "work_dir": str(WORK_DIR),
            "python_bin": PYTHON_BIN
        }
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_cors_headers()
        self.end_headers()
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode())
    
    def handle_refresh(self, country):
        """处理数据刷新请求"""
        print(f"\n[*] 收到刷新请求：{country}")
        
        try:
            # 运行 processor.py
            result = subprocess.run(
                [PYTHON_BIN, "src/processor.py", country],
                cwd=str(WORK_DIR),
                capture_output=True,
                text=True,
                timeout=120,
                encoding='utf-8'
            )
            
            if result.returncode == 0:
                # 解析输出，获取 SKU 数量
                sku_count = 0
                for line in result.stdout.split('\n'):
                    if '汇总后：' in line and 'SKU' in line:
                        try:
                            sku_count = int(line.split('汇总后：')[1].split('SKU')[0])
                        except:
                            pass
                
                response = {
                    "success": True,
                    "message": f"{country} 数据刷新成功",
                    "sku_count": sku_count,
                    "timestamp": subprocess.check_output(['date', '+%Y-%m-%d %H:%M:%S'], encoding='utf-8').strip()
                }
            else:
                response = {
                    "success": False,
                    "message": f"{country} 数据刷新失败",
                    "error": result.stderr[-500:] if result.stderr else "未知错误"
                }
        except subprocess.TimeoutExpired:
            response = {
                "success": False,
                "message": "数据处理超时，请稍后重试"
            }
        except Exception as e:
            response = {
                "success": False,
                "message": f"发生错误：{str(e)}"
            }
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_cors_headers()
        self.end_headers()
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode())
    
    def log_message(self, format, *args):
        """自定义日志格式"""
        # 只记录非 200 状态的请求和 API 请求
        if len(args) > 1 and (args[1] != '200' or '/api/' in args[0]):
            print(f"[{self.log_date_time_string()}] {args[0]} - {args[1]}")

class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True

def run_server():
    """启动服务器"""
    # 不需要切换目录，因为我们使用绝对路径
    
    with ReusableTCPServer(("", PORT), ReplenishAPIHandler) as httpd:
        print("="*60)
        print("🚀 API + Web 服务器启动成功！")
        print("="*60)
        print(f"📍 工作目录：{WORK_DIR}")
        print(f"🌐 Web 访问：http://localhost:{PORT}")
        print(f"🔧 API 端点:")
        print(f"   • GET/POST /api/refresh?country=泰国")
        print(f"   • GET /api/status")
        print("="*60)
        print("\n💡 提示：")
        print("   • 在 Web 页面点击'🔄 刷新数据'按钮会调用 API 重新处理数据")
        print("   • 修改了补充信息表后，点击刷新即可看到最新价格")
        print("   • 支持国家：泰国、马来西亚")
        print("   • 按 Ctrl+C 停止服务")
        print("="*60)
        httpd.serve_forever()

if __name__ == '__main__':
    run_server()
