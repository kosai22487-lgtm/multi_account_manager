@echo off
echo Starting Multi Account Manager...
python app.py
if errorlevel 1 (
    echo.
    echo ERROR: Application crashed!
    pause
)
