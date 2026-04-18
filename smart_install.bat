@echo off
chcp 65001 >nul
echo ========================================
echo 智能Python包安装工具
echo ========================================
echo.
echo 当前目录: %cd%
echo.

if "%1"=="" (
    echo 用法：将requirements.txt文件拖拽到此图标上
    echo.
    echo 示例：
    echo   1. 拖拽requirements.txt文件到这里
    echo   2. 或者输入: smart_install.bat requirements.txt
    echo.
    pause
    exit
)

set REQ_FILE=%1

echo 正在分析 %REQ_FILE% ...
echo.

cd /d "H:\init"
H:\PythonPortable\python.exe convert_requirements.py "%REQ_FILE%"

if exist install_packages.bat (
    echo.
    echo 生成安装脚本成功，开始安装...
    echo.
    call install_packages.bat
) else (
    echo 转换失败，请检查requirements.txt格式
)

pause