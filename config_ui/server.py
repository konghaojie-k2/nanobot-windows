#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Nanobot Windows 配置服务器
启动本地Web界面用于配置Nanobot
"""
import os
import sys
import json
import subprocess
import threading
import socket
import webbrowser

# Windows 控制台编码设置
if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

from pathlib import Path
from flask import Flask, render_template, request, jsonify

app = Flask(__name__, template_folder='templates')

# 系统托盘
tray_icon = None
tray_port = None


def refresh_tray_menu():
    """刷新托盘菜单（占位函数，会被实际实现替换）"""
    pass


# 配置目录
CONFIG_DIR = Path.home() / '.nanobot'
CONFIG_FILE = CONFIG_DIR / 'config.json'
# 本地源码路径
NANOBOT_SRC = Path(__file__).parent.parent / 'nanobot_src'
NANOBOT_PACKAGE = NANOBOT_SRC / 'nanobot'

# 全局进程
nanobot_process = None


def create_tray_icon():
    """创建系统托盘图标"""
    try:
        from pystray import Icon, Menu, MenuItem
        from PIL import Image, ImageDraw
    except ImportError:
        print("警告: pystray 或 PIL 未安装，系统托盘功能不可用")
        return None

    # 创建一个简单的图标图像
    def create_image():
        # 创建一个 64x64 的图像
        image = Image.new('RGB', (64, 64), color='#667eea')
        draw = ImageDraw.Draw(image)

        # 画一个圆形背景
        draw.ellipse([8, 8, 56, 56], fill='#764ba2')

        # 画一个猫脸 (简化版)
        # 眼睛
        draw.ellipse([20, 22, 28, 30], fill='white')
        draw.ellipse([36, 22, 44, 30], fill='white')
        draw.ellipse([22, 24, 26, 28], fill='black')
        draw.ellipse([38, 24, 42, 28], fill='black')

        # 鼻子
        draw.polygon([(32, 34), (28, 40), (36, 40)], fill='white')

        # 嘴巴
        draw.line([(32, 40), (32, 46)], fill='white', width=2)
        draw.line([(32, 46), (24, 50)], fill='white', width=2)
        draw.line([(32, 46), (40, 50)], fill='white', width=2)

        return image

    def get_menu_items():
        """获取菜单项"""
        running = nanobot_process and nanobot_process.poll() is None

        items = [
            MenuItem('🤖 Nanobot 状态', None, enabled=False),
            MenuItem('─' * 10, None, enabled=False),
        ]

        if running:
            items.extend([
                MenuItem('✓ 已运行中 (点击打开配置)', lambda: open_config()),
            ])
            items.append(MenuItem('停止 Nanobot', stop_from_tray))
        else:
            items.extend([
                MenuItem('○ 未运行', None, enabled=False),
                MenuItem('启动 Nanobot', start_from_tray),
            ])

        items.extend([
            MenuItem('─' * 10, None, enabled=False),
            MenuItem('打开配置页面', open_config),
            MenuItem('查看日志', open_log),
            MenuItem('─' * 10, None, enabled=False),
            MenuItem('退出', quit_app),
        ])

        return Menu(*items)

    def open_config():
        if tray_port:
            webbrowser.open(f'http://localhost:{tray_port}')

    def open_log():
        log_file = Path.home() / '.nanobot' / 'logs' / 'nanobot.log'
        if log_file.exists():
            subprocess.Popen(['notepad.exe', str(log_file)])

    def start_from_tray(icon, item):
        # 触发启动
        try:
            import requests
            resp = requests.post(f'http://localhost:{tray_port}/api/start', json={'mode': 'gateway'}, timeout=5)
            if resp.json().get('success'):
                refresh_tray_menu()
        except:
            pass

    def stop_from_tray(icon, item):
        global nanobot_process
        if nanobot_process and nanobot_process.poll() is None:
            nanobot_process.terminate()
            refresh_tray_menu()

    def quit_app(icon, item):
        global nanobot_process
        # 先停止 nanobot
        if nanobot_process and nanobot_process.poll() is None:
            nanobot_process.terminate()
            try:
                nanobot_process.wait(timeout=5)
            except:
                nanobot_process.kill()
        # 退出托盘
        icon.stop()

    def refresh_tray_menu():
        if tray_icon:
            tray_icon.menu = get_menu_items()
            # 更新提示文本
            running = nanobot_process and nanobot_process.poll() is None
            tray_icon.title = '🤖 Nanobot - ' + ('运行中' if running else '未运行')

    # 创建图标
    icon = Icon('nanobot', create_image(), 'Nanobot', get_menu_items())

    # 保存刷新函数到模块级别
    import sys
    sys.modules[__name__].refresh_tray_menu = refresh_tray_menu

    return icon


def run_tray():
    """运行系统托盘（阻塞）"""
    global tray_icon
    tray_icon = create_tray_icon()
    if tray_icon:
        tray_icon.run()


def find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        return s.getsockname()[1]

def load_config():
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_config(data):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def get_config():
    config = load_config()
    result = {}
    
    # Provider配置
    providers = config.get('providers', {})
    for name, data in providers.items():
        if data.get('apiKey'):
            result['provider'] = name
            result['apiKey'] = data.get('apiKey', '')
            result['baseUrl'] = data.get('baseUrl', '')
            break
    
    # Model配置
    agents = config.get('agents', {}).get('defaults', {})
    result['model'] = agents.get('model', 'bailian/qwen3.5-plus')
    
    # Feishu配置
    channels = config.get('channels', {}).get('feishu', {})
    result['feishu'] = {
        'enabled': channels.get('enabled', False),
        'appId': channels.get('appId', ''),
        'appSecret': channels.get('appSecret', ''),
        'verificationToken': channels.get('verificationToken', ''),
        'encryptKey': channels.get('encryptKey', ''),
        'allowFrom': ','.join(channels.get('allowFrom', [])),
        'mention': channels.get('groupPolicy', 'mention') == 'mention'
    }
    
    return result

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/config')
def api_config():
    return jsonify(get_config())

@app.route('/api/save-config', methods=['POST'])
def api_save_config():
    global nanobot_process

    data = request.json
    provider = data.get('provider')
    api_key = data.get('apiKey')
    model = data.get('model')
    base_url = data.get('baseUrl', '')

    config = load_config()

    # 保存provider配置
    if 'providers' not in config:
        config['providers'] = {}

    # 根据provider类型构建配置
    if provider == 'bailian':
        config['providers'] = {
            'bailian': {'apiKey': api_key, 'baseUrl': base_url} if base_url else {'apiKey': api_key}
        }
    elif provider == 'openrouter':
        config['providers'] = {
            'openrouter': {'apiKey': api_key}
        }
    elif provider == 'openai':
        config['providers'] = {
            'openai': {'apiKey': api_key}
        }
    elif provider == 'anthropic':
        config['providers'] = {
            'anthropic': {'apiKey': api_key}
        }
    elif provider == 'deepseek':
        config['providers'] = {
            'deepseek': {'apiKey': api_key, 'baseUrl': base_url} if base_url else {'apiKey': api_key}
        }
    elif provider == 'moonshot':
        config['providers'] = {
            'moonshot': {'apiKey': api_key, 'baseUrl': base_url} if base_url else {'apiKey': api_key}
        }
    elif provider == 'zhipuai':
        config['providers'] = {
            'zhipuai': {'apiKey': api_key, 'baseUrl': base_url} if base_url else {'apiKey': api_key}
        }
    elif provider == 'qwen':
        config['providers'] = {
            'qwen': {'apiKey': api_key, 'baseUrl': base_url} if base_url else {'apiKey': api_key}
        }
    elif provider == 'siliconflow':
        config['providers'] = {
            'siliconflow': {'apiKey': api_key, 'baseUrl': base_url} if base_url else {'apiKey': api_key}
        }
    elif provider == 'azure':
        config['providers'] = {
            'azure': {'apiKey': api_key, 'baseUrl': base_url} if base_url else {'apiKey': api_key}
        }

    # 保存model配置
    if 'agents' not in config:
        config['agents'] = {}
    if 'defaults' not in config['agents']:
        config['agents']['defaults'] = {}

    config['agents']['defaults']['model'] = model

    # 如果有feishu配置，保留
    if 'channels' not in config:
        config['channels'] = {}

    save_config(config)

    return jsonify({'success': True})

@app.route('/api/save-feishu', methods=['POST'])
def api_save_feishu():
    data = request.json
    
    config = load_config()
    
    if 'channels' not in config:
        config['channels'] = {}
    
    if data.get('enabled'):
        allow_from = [x.strip() for x in data.get('allowFrom', '').split(',') if x.strip()]
        
        config['channels']['feishu'] = {
            'enabled': True,
            'appId': data.get('appId', ''),
            'appSecret': data.get('appSecret', ''),
            'verificationToken': data.get('verificationToken', ''),
            'encryptKey': data.get('encryptKey', ''),
            'allowFrom': allow_from if allow_from else ['*'],
            'groupPolicy': 'mention' if data.get('mention') else 'open'
        }
    else:
        config['channels']['feishu'] = {'enabled': False}
    
    save_config(config)
    
    return jsonify({'success': True})

@app.route('/api/start', methods=['POST'])
def api_start():
    global nanobot_process

    data = request.json
    mode = data.get('mode', 'gateway')

    if nanobot_process and nanobot_process.poll() is None:
        return jsonify({'success': False, 'error': 'Nanobot 已在运行中'})

    # 确定使用本地源码还是 pip 安装
    use_local = NANOBOT_PACKAGE.exists()

    # 创建日志目录
    log_dir = Path.home() / '.nanobot' / 'logs'
    log_dir.mkdir(parents=True, exist_ok=True)
    log_file = log_dir / 'nanobot.log'

    try:
        if use_local:
            # 使用本地源码：添加到 Python 路径并启动
            env = os.environ.copy()
            python_path = str(NANOBOT_SRC)
            if 'PYTHONPATH' in env:
                env['PYTHONPATH'] = python_path + os.pathsep + env['PYTHONPATH']
            else:
                env['PYTHONPATH'] = python_path

            cmd = [sys.executable, '-m', 'nanobot', mode]
            cwd = str(NANOBOT_SRC)
            source_type = '本地源码'
        else:
            # 尝试使用 pip 安装的版本
            cmd = [sys.executable, '-m', 'nanobot', mode]
            cwd = None
            env = None
            source_type = 'PyPI'

        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"\n{'='*50}\n")
            f.write(f"启动 Nanobot ({source_type})...\n")
            f.write(f"命令: {' '.join(cmd)}\n")
            f.write(f"{'='*50}\n")

            nanobot_process = subprocess.Popen(
                cmd,
                stdout=f,
                stderr=subprocess.STDOUT,
                cwd=cwd,
                env=env
            )

        # 更新托盘状态
        try:
            refresh_tray_menu()
        except:
            pass

        return jsonify({'success': True, 'source': source_type})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/api/stop', methods=['POST'])
def api_stop():
    global nanobot_process

    if nanobot_process and nanobot_process.poll() is None:
        nanobot_process.terminate()

        # 更新托盘状态
        try:
            refresh_tray_menu()
        except:
            pass

        return jsonify({'success': True})

    return jsonify({'success': False, 'error': 'Nanobot 未运行'})

@app.route('/api/status')
def api_status():
    global nanobot_process
    
    if nanobot_process and nanobot_process.poll() is None:
        return jsonify({'running': True})
    
    return jsonify({'running': False})

def open_browser(port):
    webbrowser.open(f'http://localhost:{port}')


def run_nanobot(mode='gateway'):
    """直接运行 nanobot（不启动配置界面）"""
    # 添加源码路径
    if NANOBOT_PACKAGE.exists():
        sys.path.insert(0, str(NANOBOT_SRC))

    print(f"启动 Nanobot ({mode})...")
    print(f"配置: {CONFIG_FILE}")

    # 设置环境变量
    env = os.environ.copy()
    if NANOBOT_PACKAGE.exists():
        env['PYTHONPATH'] = str(NANOBOT_SRC)

    # 直接运行
    cmd = [sys.executable, '-m', 'nanobot', mode]
    cwd = str(NANOBOT_SRC) if NANOBOT_PACKAGE.exists() else None

    try:
        # 创建日志目录
        log_dir = Path.home() / '.nanobot' / 'logs'
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / 'nanobot.log'

        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(f"\n{'='*50}\n")
            f.write(f"启动 Nanobot (命令行模式)...\n")
            f.write(f"{'='*50}\n")
            subprocess.run(cmd, cwd=cwd, env=env, stdout=f, stderr=subprocess.STDOUT)
    except Exception as e:
        print(f"启动失败: {e}")
        sys.exit(1)


def main():
    """主入口，支持两种模式"""
    global tray_port
    args = sys.argv[1:]

    if '--run' in args or '-r' in args:
        # 直接运行模式
        mode = 'gateway'
        if '--mode' in args:
            idx = args.index('--mode')
            if idx + 1 < len(args):
                mode = args[idx + 1]
        run_nanobot(mode)
    else:
        # 配置界面模式（默认）
        port = find_free_port()
        tray_port = port

        # 检查是否已有配置
        config = load_config()
        has_provider = False
        providers = config.get('providers', {})
        for name, data in providers.items():
            if data.get('apiKey'):
                has_provider = True
                break

        if has_provider:
            # 已有配置，不打开浏览器，只显示托盘
            print(f"""
╔═══════════════════════════════════════════════════════════╗
║                    🤖 Nanobot 已就绪                        ║
║              超轻量级个人 AI 助手 - Windows 一键安装          ║
╠═══════════════════════════════════════════════════════════╣
║   右下角托盘图标可查看状态/启动/停止                          ║
║   或访问配置页面: http://localhost:{port}                     ║
╚═══════════════════════════════════════════════════════════╝
            """)
        else:
            # 首次配置，打开浏览器
            print(f"""
╔═══════════════════════════════════════════════════════════╗
║                    🤖 Nanobot 配置向导                       ║
║              超轻量级个人 AI 助手 - Windows 一键安装          ║
╠═══════════════════════════════════════════════════════════╣
║   首次配置中...                                             ║
║   右下角托盘图标可查看状态/启动/停止                          ║
║   配置页面: http://localhost:{port}                          ║
╚═══════════════════════════════════════════════════════════╝
            """)
            # 自动打开浏览器
            threading.Timer(1, open_browser, args=(port,)).start()

        # 启动系统托盘（后台线程）
        tray_thread = threading.Thread(target=run_tray, daemon=True)
        tray_thread.start()

        app.run(host='0.0.0.0', port=port, debug=False)


if __name__ == '__main__':
    main()
