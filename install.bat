@echo off
echo ========================================
echo Multi Account Manager - Auto Install
echo ========================================
echo.

echo [1/3] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed!
    echo Please install Python from https://python.org
    pause
    exit /b 1
)

echo [2/3] Installing requirements...
pip install -r requirements.txt

echo [3/3] Done!
echo.
echo ========================================
echo Installation Complete!
echo Run "run.bat" to start the application.
echo ========================================
pause
