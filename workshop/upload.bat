@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === Building UkrainianLocalization ===
python ..\build.py
if errorlevel 1 (
    echo Build failed!
    pause
    exit /b 1
)
echo.
echo === Uploading to Steam Workshop ===
cd /d "%~dp0uploader"
ModUploader.exe upload -w "..\UkrainianLocalization"
pause
