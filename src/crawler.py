#!/usr/bin/env python3
"""
电商数据自动化采集工具 - 第一步
从妙手和 EasyBoss 下载销售数据
"""

import os
import sys
import yaml
import time
import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright

class Config:
    """配置管理"""
    def __init__(self, config_path="config/config.yaml"):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.data = yaml.safe_load(f)
    
    def get(self, key, default=None):
        keys = key.split('.')
        value = self.data
        for k in keys:
            value = value.get(k, default) if isinstance(value, dict) else default
        return value

class MiaoshouCrawler:
    """妙手 ERP 数据采集"""
    
    def __init__(self, config, download_dir):
        self.config = config
        self.download_dir = download_dir
        self.username = config.get('miaoshou.username')
        self.password = config.get('miaoshou.password')
        self.url = config.get('miaoshou.url')
        self.downloaded_files = []
        
    def run(self, page):
        """执行采集流程"""
        print("\n" + "="*50)
        print("🚀 开始采集【妙手】数据...")
        print("="*50)
        
        # 1. 登录（需要处理验证码）
        self._login(page)
        
        # 2. 处理可能的弹窗
        self._handle_popups(page)
        
        # 3. 进入产品分析页面
        self._navigate_to_product_analysis(page)
        
        # 4. 设置筛选条件
        self._apply_filters(page)
        
        # 5. 导出数据
        self._export_data(page)
        
        print("✅ 妙手数据采集完成")
    
    def _login(self, page):
        """登录妙手 - 需要手工输入验证码"""
        print("\n  → 正在打开妙手登录页...")
        page.goto(f"{self.url}/login", wait_until="domcontentloaded")
        time.sleep(2)
        
        print("  → 等待页面加载...")
        time.sleep(3)
        
        # 尝试多种方式填写账号
        print("  → 正在填写账号密码...")
        
        # 方法1: 通过 placeholder
        try:
            username_input = page.locator('input[placeholder*="账号"], input[placeholder*="手机"], input[placeholder*="用户名"]').first
            if username_input.is_visible():
                username_input.fill(self.username)
                print("    ✓ 账号已填写 (placeholder)")
        except:
            pass
        
        # 方法2: 通过 type
        try:
            username_input = page.locator('input[type="text"]').first
            if username_input.is_visible():
                username_input.fill(self.username)
                print("    ✓ 账号已填写 (type=text)")
        except:
            pass
        
        # 填写密码
        try:
            password_input = page.locator('input[type="password"]').first
            if password_input.is_visible():
                password_input.fill(self.password)
                print("    ✓ 密码已填写")
        except:
            pass
        
        print("\n" + "⚠️"*20)
        print("  【需要手工操作】")
        print("  1. 检查账号密码是否已填入")
        print("  2. 在浏览器中查看并输入验证码")
        print("  3. 点击登录按钮")
        print("  4. 关闭任何弹窗")
        print("  完成后按回车键继续...")
        print("⚠️"*20 + "\n")
        
        input("  准备好后按回车继续...")
        
        # 等待页面稳定
        time.sleep(3)
        print("  ✓ 继续执行")
    
    def _handle_popups(self, page):
        """处理可能的弹窗"""
        print("\n  → 检查是否有弹窗...")
        
        # 尝试点击常见的关闭/确定按钮
        popup_buttons = [
            'button:has-text("确定")',
            'button:has-text("关闭")',
            'button:has-text("知道了")',
            'button:has-text("OK")',
            '.ant-modal-close',
            '.ant-drawer-close',
            '[class*="close"]',
            '[class*="Close"]'
        ]
        
        for selector in popup_buttons:
            try:
                btn = page.locator(selector).first
                if btn.is_visible():
                    btn.click()
                    time.sleep(1)
                    print(f"    ✓ 关闭了弹窗: {selector}")
            except:
                pass
        
        print("  ✓ 弹窗处理完成")
    
    def _navigate_to_product_analysis(self, page):
        """导航到产品分析页面"""
        print("\n  → 导航到产品分析页面...")
        page.goto(f"{self.url}/stat/item/sale", wait_until="domcontentloaded")
        time.sleep(3)
        
        # 再次处理弹窗
        self._handle_popups(page)
        
        print("  ✓ 已进入产品分析页面")
    
    def _apply_filters(self, page):
        """应用筛选条件"""
        print("\n  → 设置筛选条件...")
        
        # 提示用户手工设置筛选条件
        print("\n" + "📋"*20)
        print("  请手工设置以下筛选条件：")
        print("  1. 第一行选择：近30天")
        print("  2. 维度：按SKU（单品）")
        print("  3. 平台：全选")
        print("  4. 店铺：泰国1店")
        print("  5. 点击查询")
        print("📋"*20 + "\n")
        
        input("  设置完成后按回车继续...")
        time.sleep(2)
        
        print("  ✓ 筛选条件已应用")
    
    def _export_data(self, page):
        """导出数据"""
        print("\n  → 准备导出数据...")
        
        # 设置下载监听
        downloaded_file = []
        
        def handle_download(download):
            """处理下载"""
            suggested = download.suggested_filename
            save_path = os.path.join(self.download_dir, "1-妙手泰国.xlsx")
            try:
                download.save_as(save_path)
                downloaded_file.append(save_path)
                print(f"    ✓ 文件已保存: {save_path}")
            except Exception as e:
                print(f"    ⚠️ 保存失败: {e}")
                downloaded_file.append(suggested)
        
        page.on("download", handle_download)
        
        print("\n" + "📥"*20)
        print("  请手工操作导出：")
        print("  1. 点击导出按钮")
        print("  2. 选择导出筛选结果")
        print("  3. 等待下载完成（文件会自动保存为 1-妙手泰国.xlsx）")
        print("📥"*20 + "\n")
        
        input("  导出完成后按回车继续...")
        
        # 检查是否有文件被下载
        if downloaded_file:
            print(f"  ✓ 检测到下载: {downloaded_file[0]}")
        else:
            print("  ⚠️ 未检测到自动下载")
            print(f"  请检查浏览器默认下载目录，手动将文件移动到: {self.download_dir}")
            print("  并重命名为: 1-妙手泰国.xlsx")

class EasyBossCrawler:
    """EasyBoss 数据采集"""
    
    def __init__(self, config, download_dir):
        self.config = config
        self.download_dir = download_dir
        self.username = config.get('easyboss.username')
        self.password = config.get('easyboss.password')
        self.url = config.get('easyboss.url')
    
    def run(self, page):
        """执行采集流程"""
        print("\n" + "="*50)
        print("🚀 开始采集【EasyBoss】数据...")
        print("="*50)
        
        # 1. 登录
        self._login(page)
        
        # 2. 处理弹窗
        self._handle_popups(page)
        
        # 3. 进入销售统计页面
        self._navigate_to_sale_stat(page)
        
        # 4. 设置筛选条件
        self._apply_filters(page)
        
        # 5. 导出数据
        self._export_data(page)
        
        print("✅ EasyBoss 数据采集完成")
    
    def _login(self, page):
        """登录 EasyBoss"""
        print("\n  → 正在打开 EasyBoss 登录页...")
        page.goto(f"{self.url}/login", wait_until="domcontentloaded")
        time.sleep(3)
        
        print("  → 正在填写账号密码...")
        
        # 尝试填写账号
        try:
            # 方法1: placeholder
            username_input = page.locator('input[placeholder*="手机"], input[placeholder*="邮箱"], input[placeholder*="账号"]').first
            if username_input.is_visible():
                username_input.fill(self.username)
                print("    ✓ 账号已填写")
        except:
            # 方法2: 第一个文本输入框
            try:
                username_input = page.locator('input[type="text"]').first
                if username_input.is_visible():
                    username_input.fill(self.username)
                    print("    ✓ 账号已填写")
            except:
                pass
        
        # 填写密码
        try:
            password_input = page.locator('input[type="password"]').first
            if password_input.is_visible():
                password_input.fill(self.password)
                print("    ✓ 密码已填写")
        except:
            pass
        
        print("\n" + "⚠️"*20)
        print("  【需要手工操作】")
        print("  1. 检查账号密码是否已填入")
        print("  2. 点击登录按钮")
        print("  3. 关闭任何弹窗")
        print("  完成后按回车继续...")
        print("⚠️"*20 + "\n")
        
        input("  准备好后按回车继续...")
        time.sleep(3)
        print("  ✓ 继续执行")
    
    def _handle_popups(self, page):
        """处理可能的弹窗"""
        print("\n  → 检查是否有弹窗...")
        
        popup_buttons = [
            'button:has-text("确定")',
            'button:has-text("关闭")',
            'button:has-text("知道了")',
            'button:has-text("OK")',
            '.ant-modal-close',
            '.ant-drawer-close'
        ]
        
        for selector in popup_buttons:
            try:
                btn = page.locator(selector).first
                if btn.is_visible():
                    btn.click()
                    time.sleep(1)
                    print(f"    ✓ 关闭了弹窗")
            except:
                pass
        
        print("  ✓ 弹窗处理完成")
    
    def _navigate_to_sale_stat(self, page):
        """导航到销售统计页面"""
        print("\n  → 导航到销售统计页面...")
        page.goto(f"{self.url}/stat/item/sale", wait_until="domcontentloaded")
        time.sleep(3)
        
        self._handle_popups(page)
        
        print("  ✓ 已进入销售统计页面")
    
    def _apply_filters(self, page):
        """应用筛选条件"""
        print("\n  → 设置筛选条件...")
        
        print("\n" + "📋"*20)
        print("  请手工设置以下筛选条件：")
        print("  1. 平台：全选")
        print("  2. 站点：全选")
        print("  3. 店铺：泰国本土店-05，泰国本土店-01")
        print("  4. 维度：按SPU（产品）")
        print("  5. 时间：30天内")
        print("  6. 点击查询")
        print("📋"*20 + "\n")
        
        input("  设置完成后按回车继续...")
        time.sleep(2)
        
        print("  ✓ 筛选条件已应用")
    
    def _export_data(self, page):
        """导出数据"""
        print("\n  → 准备导出数据...")
        
        # 设置下载监听
        downloaded_file = []
        
        def handle_download(download):
            """处理下载"""
            suggested = download.suggested_filename
            save_path = os.path.join(self.download_dir, "1-EASYBOSS.xlsx")
            try:
                download.save_as(save_path)
                downloaded_file.append(save_path)
                print(f"    ✓ 文件已保存: {save_path}")
            except Exception as e:
                print(f"    ⚠️ 保存失败: {e}")
                downloaded_file.append(suggested)
        
        page.on("download", handle_download)
        
        print("\n" + "📥"*20)
        print("  请手工操作导出：")
        print("  1. 点击导出按钮")
        print("  2. 确认导出")
        print("  3. 等待下载完成（文件会自动保存为 1-EASYBOSS.xlsx）")
        print("📥"*20 + "\n")
        
        input("  导出完成后按回车继续...")
        
        # 检查是否有文件被下载
        if downloaded_file:
            print(f"  ✓ 检测到下载: {downloaded_file[0]}")
        else:
            print("  ⚠️ 未检测到自动下载")
            print(f"  请检查浏览器默认下载目录，手动将文件移动到: {self.download_dir}")
            print("  并重命名为: 1-EASYBOSS.xlsx")

def find_chrome_download_dir():
    """尝试找到 Chrome 默认下载目录"""
    home = Path.home()
    possible_paths = [
        home / "Downloads",
        home / "下载",
        home / ".local/share/Trash/files",  # 以防万一
    ]
    for path in possible_paths:
        if path.exists():
            return str(path)
    return str(home / "Downloads")

def main():
    """主函数"""
    # 加载配置
    config_path = Path(__file__).parent.parent / "config" / "config.yaml"
    config = Config(str(config_path))
    
    # 检查配置
    if not config.get('miaoshou.username') or not config.get('easyboss.username'):
        print("⚠️ 请先填写 config/config.yaml 中的账号密码")
        return
    
    download_dir = str(Path(__file__).parent.parent / "downloads")
    os.makedirs(download_dir, exist_ok=True)
    
    print("\n" + "="*60)
    print("  电商数据自动化采集工具")
    print("="*60)
    print("\n📌 说明：")
    print("  由于网站反爬虫和弹窗复杂，采用半自动化方式：")
    print("  - 脚本自动填写账号密码")
    print("  - 需要手工处理验证码、弹窗和点击")
    print("  - 筛选条件和导出也需手工完成")
    print("="*60)
    
    with sync_playwright() as p:
        # 启动浏览器（非无头模式，方便交互）
        browser = p.chromium.launch(
            headless=False,
            args=['--disable-blink-features=AutomationControlled']
        )
        
        # 创建上下文时设置下载目录
        context = browser.new_context(
            accept_downloads=True,
            viewport={'width': 1920, 'height': 1080},
            locale='zh-CN',
            timezone_id='Asia/Shanghai'
        )
        
        # 设置下载路径（每个页面独立设置）
        context.set_default_timeout(30000)
        
        page = context.new_page()
        
        try:
            # 采集妙手数据
            miaoshou = MiaoshouCrawler(config, download_dir)
            miaoshou.run(page)
            
            print("\n" + "-"*60)
            
            # 采集 EasyBoss 数据
            easyboss = EasyBossCrawler(config, download_dir)
            easyboss.run(page)
            
            print("\n" + "="*60)
            print("🎉 所有数据采集步骤完成！")
            print(f"📁 下载目录: {download_dir}")
            
            # 列出下载的文件
            files = os.listdir(download_dir)
            if files:
                print("\n📄 已下载文件:")
                for f in files:
                    print(f"   - {f}")
            else:
                print("\n⚠️ 下载目录为空")
                chrome_download = find_chrome_download_dir()
                print(f"   请检查浏览器默认下载目录: {chrome_download}")
                print("   手动将文件复制到:", download_dir)
            
            print("\n请确保文件命名为:")
            print("  - 1-妙手泰国.xlsx")
            print("  - 1-EASYBOSS.xlsx")
            print("="*60)
            
        except Exception as e:
            print(f"\n❌ 采集失败: {e}")
            import traceback
            traceback.print_exc()
        
        finally:
            input("\n按回车键关闭浏览器...")
            browser.close()

if __name__ == "__main__":
    main()
