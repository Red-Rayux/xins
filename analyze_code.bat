@echo off
chcp 65001 >nul
echo ========================================
echo 分析代码并生成依赖包列表
echo ========================================
echo.
echo 当前目录: %cd%
echo.

if "%1"=="" (
    echo 用法：将项目文件夹拖拽到此图标上
    echo.
    echo 示例：
    echo   1. 拖拽包含Python代码的文件夹到这里
    echo   2. 或者输入: analyze_code.bat H:\MyCode
    echo.
    pause
    exit
)

set CODE_DIR=%1

echo 正在分析 %CODE_DIR% 中的Python代码...
echo.

cd /d "H:\init"
H:\PythonPortable\python.exe convert_requirements.py --code-dir "%CODE_DIR%"

echo.
echo 分析完成！请查看生成的 requirements_converted.txt
pause