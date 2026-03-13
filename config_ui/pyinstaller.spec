# -*- mode: python ; coding: utf-8 -*-
import os
from PyInstaller.utils.hooks import collect_all, collect_data_files

# 获取脚本所在目录
script_dir = os.path.dirname(os.path.abspath(SPEC))
nanobot_src = os.path.join(script_dir, '..', 'nanobot_src')

# 收集所有依赖
datas = []
binaries = []
hiddenimports = []

# Flask 及相关
for mod in ['flask', 'jinja2', 'werkzeug', 'click', 'itsdangerous']:
    try:
        d, b, h = collect_all(mod)
        datas += d
        binaries += b
        hiddenimports += h
    except:
        pass

# 收集 nanobot 源码
datas.append((os.path.join(nanobot_src, 'nanobot'), 'nanobot'))
datas.append((os.path.join(nanobot_src, 'bridge'), 'bridge'))
datas.append((os.path.join(script_dir, 'templates'), 'templates'))

# 系统托盘
for mod in ['pystray', 'PIL', 'Pillow', 'six', 'pywin32_ctypes']:
    try:
        d, b, h = collect_all(mod)
        datas += d
        binaries += b
        hiddenimports += h
    except:
        hiddenimports.append(mod)

# 其他关键依赖
for mod in [
    'pydantic', 'pydantic_settings', 'litellm', 'typer', 'loguru', 'rich',
    'websockets', 'websocket_client', 'httpx', 'oauth_cli_kit',
    'readability_lxml', 'croniter', 'lark_oapi', 'dingtalk_stream',
    'python_telegram_bot', 'slack_sdk', 'slackify_markdown',
    'python_socks', 'prompt_toolkit', 'mcp', 'json_repair', 'chardet',
    'openai', 'tiktoken', 'socksio', 'python_socketio', 'msgpack',
    'requests', 'urllib3', 'certifi', 'charset_normalizer', 'idna',
    'aiohttp', 'cryptography', 'pyyaml', 'lxml', 'markdown_it_py',
    'multidict', 'yarl', 'aiosignal', 'frozenlist',
    'python_engineio', 'python_multipart',
]:
    try:
        d, b, h = collect_all(mod)
        datas += d
        binaries += b
        hiddenimports += h
    except:
        hiddenimports.append(mod)

# 添加额外的数据文件
hiddenimports += [
    'flask',
    'jinja2',
    'werkzeug',
    'click',
    'pystray._win32',
    'win32api',
    'win32con',
    'win32gui',
]

block_cipher = None

a = Analysis(
    ['server.py'],
    pathex=[nanobot_src],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Nanobot',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='nanobot.ico',
)
