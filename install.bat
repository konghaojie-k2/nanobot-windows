@echo off
chcp 65001 >nul
title Nanobot 安装向导

echo.
echo ╔═══════════════════════════════════════════════════════════╗
echo ║              🤖 Nanobot - Windows 一键安装                  ║
echo ║              超轻量级个人 AI 助手                            ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.

:: 检查Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到 Python，请先安装 Python 3.11+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/5] 检查 Python 环境... OK

:: 检查本地源码
set "NANOBOT_SRC=%~dp0nanobot_src"
if exist "%NANOBOT_SRC%\nanobot" (
    echo [2/5] 检查本地源码... OK (使用本地源码)
    set "USE_LOCAL=1"
) else (
    echo [2/5] 检查本地源码... 未找到，将使用 PyPI 版本
    set "USE_LOCAL=0"
)

:: 安装依赖
echo [3/5] 安装依赖...
pip install flask pyinstaller --break-system-packages >nul 2>&1
if %errorlevel% neq 0 (
    pip install flask pyinstaller >nul 2>&1
)

:: 如果有本地源码，安装 nanobot 的依赖
if "%USE_LOCAL%"=="1" (
    pip install typer litellm pydantic pydantic-settings websockets websocket-client httpx oauth-cli-kit loguru readability-lxml rich croniter dingtalk-stream python-telegram-bot lark-oapi socksio python-socketio msgpack slack-sdk slackify-markdown botpy python-socks prompt-toolkit mcp json-repair chardet openai tiktoken --break-system-packages >nul 2>&1
    if %errorlevel% neq 0 (
        pip install typer litellm pydantic pydantic-settings websockets websocket-client httpx oauth-cli-kit loguru readability-lxml rich croniter dingtalk-stream python-telegram-bot lark-oapi socksio python-socketio msgpack slack-sdk slackify-markdown botpy python-socks prompt-toolkit mcp json-repair chardet openai tiktoken >nul 2>&1
    )
)
echo [3/5] 安装依赖... OK

:: 检查是否是打包模式
if "%1"=="--packaged" goto :run_packaged
if "%1"=="--run" goto :run_packaged

echo [4/5] 启动配置界面...
echo.
echo 请在浏览器中打开配置页面完成设置
echo 关闭此窗口将停止服务
echo.

:: 启动配置服务器
cd /d "%~dp0config_ui"
python server.py

pause
exit /b 0

:run_packaged
echo [4/5] 启动 Nanobot...
echo.

:: 创建配置目录
if not exist "%USERPROFILE%\.nanobot" mkdir "%USERPROFILE%\.nanobot"

:: 检查本地源码
if "%USE_LOCAL%"=="1" (
    set "PYTHONPATH=%~dp0nanobot_src;%PYTHONPATH%"
    cd /d "%~dp0nanobot_src"
    python -m nanobot gateway
) else (
    python -m nanobot gateway
)

pause
