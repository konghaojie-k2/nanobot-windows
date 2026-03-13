@echo off
chcp 65001 >nul
title Nanobot 打包工具

echo.
echo ╔═══════════════════════════════════════════════════════════╗
echo ║              🤖 Nanobot - EXE 打包工具                    ║
echo ╚═══════════════════════════════════════════════════════════╝
echo.

:: 检查Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] 未检测到 Python，请先安装 Python 3.11+
    pause
    exit /b 1
)

echo [1/3] 安装打包依赖...
pip install pyinstaller flask --break-system-packages >nul 2>&1
if %errorlevel% neq 0 (
    pip install pyinstaller flask >nul 2>&1
)
echo [1/3] OK

echo.
echo [2/3] 开始打包...
echo.

cd /d "%~dp0config_ui"

:: 使用 spec 文件打包
pyinstaller pyinstaller.spec --clean

if %errorlevel% neq 0 (
    echo.
    echo [错误] 打包失败
    pause
    exit /b 1
)

echo.
echo [3/3] 打包完成!
echo.

:: 复制EXE到根目录
if exist "dist\Nanobot.exe" (
    copy "dist\Nanobot.exe" "%~dp0Nanobot.exe" >nul
    echo EXE 文件已生成: %~dp0Nanobot.exe
) else (
    echo EXE 文件在: %~dp0config_ui\dist\Nanobot.exe
)

echo.
echo 使用方法:
echo 1. 双击 Nanobot.exe 打开配置界面
echo 2. 使用 --run 参数直接运行: Nanobot.exe --run
echo.
pause
