@echo off
chcp 65001 >nul
cd /d "%~dp0"

set PY=%LOCALAPPDATA%\Python\pythoncore-3.15-64\python.exe
if not exist "%PY%" set PY=python

echo [1/3] 生成加密字节码 secure_blob.py
"%PY%" tools\pack_code.py || goto :err

echo [2/3] 生成资源指纹 asset_manifest.py
"%PY%" tools\make_manifest.py || goto :err

echo [3/3] 打包 exe
"%PY%" -m PyInstaller --noconfirm --clean --onefile --windowed --optimize 2 ^
  --name "洛圣都警察局报告填写器" ^
  --icon "assets\app.ico" ^
  --add-data "assets;assets" ^
  --exclude-module PySide6 ^
  --exclude-module shiboken6 ^
  --exclude-module numpy ^
  --exclude-module lapd_report_app ^
  --exclude-module report_export ^
  --exclude-module protect ^
  --collect-submodules reportlab --collect-data reportlab ^
  --collect-submodules docx --collect-data docx ^
  --collect-submodules PIL --collect-submodules xml ^
  --collect-submodules tkinter --collect-data tkinter ^
  app_entry.py || goto :err

if exist build rmdir /s /q build
if exist "洛圣都警察局报告填写器.spec" del "洛圣都警察局报告填写器.spec"

echo.
echo 打包完成，可执行文件位于 dist 目录。
pause
exit /b 0

:err
echo.
echo 打包失败，请查看上面的报错。
pause
exit /b 1
