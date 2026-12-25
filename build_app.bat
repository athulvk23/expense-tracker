@echo off
cd /d "%~dp0"

REM Install PyInstaller if not already installed
pip show pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing PyInstaller...
    pip install pyinstaller
)

REM Build the app
pyinstaller --onefile --windowed expense_tracker.py

echo.
echo Build complete! Your app is in the dist folder as expense_tracker.exe
echo Press any key to exit...
pause
