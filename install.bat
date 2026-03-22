@echo off
chcp 65001 >nul 2>&1
setlocal enabledelayedexpansion

:: ═══════════════════════════════════════════════════════════════
::  Nanobot Windows 一键安装脚本
::  超轻量级个人 AI 助手
:: ═══════════════════════════════════════════════════════════════

:init
title Nanobot 安装向导
color 0B

echo.
echo  ██╗  ██╗ ██████╗ ████████╗ ██████╗     ██╗  ██╗██╗   ██╗███╗   ██╗██╗  ██╗███████╗██████╗
echo  ██║  ██║██╔═══██╗╚══██╔══╝██╔═══██╗    ██║ ██╔╝██║   ██║████╗  ██║██║ ██╔╝██╔════╝██╔══██╗
echo  ███████║██║   ██║   ██║   ██║   ██║    █████╔╝ ██║   ██║██╔██╗ ██║█████╔╝ █████╗  ██████╔╝
echo  ██╔══██║██║   ██║   ██║   ██║   ██║    ██╔═██╗ ██║   ██║██║╚██╗██║██╔═██╗ ██╔══╝  ██╔══██╗
echo  ██║  ██║╚██████╔╝   ██║   ╚██████╔╝    ██║  ██╗╚██████╔╝██║ ╚████║██║  ██╗███████╗██║  ██║
echo  ╚═╝  ╚═╝ ╚═════╝    ╚═╝    ╚═════╝     ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
echo.
echo  超轻量级个人 AI 助手 - Windows 一键安装
echo  ───────────────────────────────────────────
echo.

:: ═══════════════════════════════════════════════════════════════
::  Step 1: 检查 Python
:: ═══════════════════════════════════════════════════════════════
:check_python
echo  [1/4] 检查 Python 环境...

python --version >nul 2>&1
if %errorlevel% neq 0 (
    color 0C
    echo.
    echo  [错误] 未检测到 Python，请先安装 Python 3.11 或更高版本
    echo.
    echo  下载地址: https://www.python.org/downloads/
    echo  注意: 安装时请勾选 "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

:: 检查 Python 版本（需要 3.11+）
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYVER=%%i
for /f "tokens=1,2 delims=." %%a in ("!PYVER!") do (
    set PYMAJOR=%%a
    set PYMINOR=%%b
)

:: 版本号比较：major*100 + minor
set /a PYVER_NUM = !PYMAJOR! * 100 + !PYMINOR!
if !PYVER_NUM! LSS 311 (
    color 0C
    echo.
    echo  [错误] Python 版本过低！
    echo  检测到: Python !PYVER!
    echo  要求:   Python 3.11+
    echo.
    echo  请升级: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo  [1/4] 检查 Python 环境... OK (Python !PYVER!)

:: ═══════════════════════════════════════════════════════════════
::  Step 2: 安装依赖
:: ═══════════════════════════════════════════════════════════════
:install_deps
echo  [2/4] 安装依赖（首次可能需要 1-3 分钟）...

pip install --quiet nanobot-ai 2>nul
if %errorlevel% neq 0 (
    pip install nanobot-ai
    if %errorlevel% neq 0 (
        color 0C
        echo.
        echo  [错误] nanobot 安装失败，请检查网络后重试
        echo  或手动运行: pip install nanobot-ai
        echo.
        pause
        exit /b 1
    )
)

pip install --quiet flask pyinstaller 2>nul
if %errorlevel! neq 0 (
    pip install flask pyinstaller
)

echo  [2/4] 安装依赖... OK

:: ═══════════════════════════════════════════════════════════════
::  Step 3: 启动配置界面
:: ═══════════════════════════════════════════════════════════════
:launch_ui
echo.
echo  [3/4] 启动配置界面...
echo.
echo  正在打开浏览器，关闭此窗口将停止服务
echo  如果浏览器没有自动打开，请手动访问: http://localhost:18765
echo.

:: 启动 Flask 配置服务器（新窗口中运行，不阻塞）
start "Nanobot 配置向导" cmd /c "title Nanobot 配置向导 && python \"%~dp0config_ui\server.py\" && pause"

:: 等待服务器启动
timeout /t 3 /nobreak >nul

:: 自动打开浏览器
start http://localhost:18765

echo  [3/4] 启动配置界面... OK
echo.
echo  ═══════════════════════════════════════════════════════════════
echo.
echo   安装完成！配置向导已在浏览器中打开。
echo.
echo   下一步:
echo   1. 选择大模型提供商并填写 API Key
echo   2. （可选）配置飞书机器人
echo   3. 点击"启动 Nanobot"
echo.
echo   打包成 EXE: 运行 build.bat
echo.
echo  ═══════════════════════════════════════════════════════════════
echo.

pause
exit /b 0
