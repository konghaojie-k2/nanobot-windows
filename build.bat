@echo off
chcp 65001 >nul 2>&1
setlocal enabledelayedexpansion

:: ═══════════════════════════════════════════════════════════════
::  Nanobot EXE 打包工具
::  使用 PyInstaller 将配置界面打包为独立可执行文件
:: ═══════════════════════════════════════════════════════════════

:init
title Nanobot EXE 打包工具
color 0B

echo.
echo  ██╗  ██╗██╗   ██╗███╗   ██╗██╗  ██╗███████╗██████╗
echo  ██║  ██║██║   ██║████╗  ██║██║ ██╔╝██╔════╝██╔══██╗
echo  ███████║██║   ██║██╔██╗ ██║█████╔╝ █████╗  ██████╔╝
echo  ██╔══██║██║   ██║██║╚██╗██║██╔═██╗ ██╔══╝  ██╔══██╗
echo  ██║  ██║╚██████╔╝██║ ╚████║██║  ██╗███████╗██║  ██║
echo  ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═══╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
echo.
echo  Nanobot Windows EXE 打包工具
echo  ───────────────────────────────────────────
echo.

:: ═══════════════════════════════════════════════════════════════
::  检查 Python
:: ═══════════════════════════════════════════════════════════════
echo  [1/4] 检查环境...

python --version >nul 2>&1
if %errorlevel% neq 0 (
    color 0C
    echo.
    echo  [错误] 未检测到 Python，请先运行 install.bat
    pause
    exit /b 1
)

echo  [1/4] 检查环境... OK

:: ═══════════════════════════════════════════════════════════════
::  安装打包依赖
:: ═══════════════════════════════════════════════════════════════
echo  [2/4] 安装打包依赖...

pip install --quiet pyinstaller 2>nul
if %errorlevel! neq 0 (
    pip install pyinstaller
)

echo  [2/4] 安装打包依赖... OK

:: ═══════════════════════════════════════════════════════════════
::  开始打包
:: ═══════════════════════════════════════════════════════════════
echo.
echo  [3/4] 开始打包（首次可能需要 2-5 分钟）...
echo.

cd /d "%~dp0config_ui"

:: 清理旧构建
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist

:: PyInstaller 打包参数
:: --noconsole: Windows GUI 程序不显示黑窗口
:: --onefile: 打包成单一 exe 文件
:: --add-data: 包含 templates 目录
pyinstaller ^
    --name Nanobot ^
    --noconsole ^
    --onefile ^
    --add-data "templates;templates" ^
    --hidden-import flask ^
    --hidden-import werkzeug ^
    --hidden-import jinja2 ^
    --hidden-import markupsafe ^
    --hidden-import click ^
    --hidden-import itsdangerous ^
    --clean ^
    --noconfirm ^
    server.py

if %errorlevel! neq 0 (
    color 0C
    echo.
    echo  [错误] 打包失败，请检查上方错误信息
    echo.
    pause
    exit /b 1
)

:: ═══════════════════════════════════════════════════════════════
::  整理输出
:: ═══════════════════════════════════════════════════════════════
echo.
echo  [4/4] 整理输出文件...

:: 复制 EXE 到根目录
if exist "dist\Nanobot.exe" (
    copy /y "dist\Nanobot.exe" "%~dp0Nanobot.exe" >nul
    echo  [4/4] 整理输出文件... OK
) else (
    color 0C
    echo.
    echo  [错误] 打包完成但未找到 EXE 文件
    pause
    exit /b 1
)

:: 获取文件大小
for %%i in ("%~dp0Nanobot.exe") do set EXESIZE=%%~zi
set EXESIZE_MB=!EXESIZE:~0,-6!.!EXESIZE:~-6,-3!MB

echo.
color 0A
echo  ═══════════════════════════════════════════════════════════════
echo.
echo   打包完成！
echo.
echo   EXE 文件: %~dp0Nanobot.exe
echo   文件大小: !EXESIZE_MB!
echo.
echo   使用方法:
echo   1. 双击 Nanobot.exe 打开配置界面
echo   2. 配置完成后点击"启动 Nanobot"
echo   3. 关闭配置界面后 Nanobot 在后台继续运行
echo   4. 双击 Nanobot.exe 可再次打开配置界面
echo.
echo  ═══════════════════════════════════════════════════════════════
echo.

pause
exit /b 0
