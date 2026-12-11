@echo off
chcp 65001 >nul
cd /d "%~dp0"

set PY=%LOCALAPPDATA%\Python\pythoncore-3.15-64\python.exe
if not exist "%PY%" set PY=python

"%PY%" -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name "洛圣都警察局报告填写器" ^
  --icon "assets\app.ico" ^
  --add-data "assets;assets" ^
  --exclude-module PySide6 ^
  --exclude-module shiboken6 ^
  lapd_report_app.py

echo.
echo 打包完成，可执行文件位于 dist 目录。
pause

