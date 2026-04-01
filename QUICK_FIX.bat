@echo off
echo ============================================================
echo   KK Pharmacy - QUICK FIX (No compilation needed)
echo ============================================================
echo.

cd /d "%~dp0"

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Installing PyQt6 (pre-built wheels only)...
pip uninstall PyQt6 PyQt6-Qt6 PyQt6-sip -y
pip install PyQt6 --only-binary :all:

echo.
echo Cleaning old builds...
rmdir /s /q dist 2>nul
rmdir /s /q build 2>nul

echo.
echo Building executable...
pyinstaller --noconfirm --onedir --windowed --name KKPharmacy --collect-all PyQt6 main.py

echo.
if exist "dist\KKPharmacy\KKPharmacy.exe" (
    echo BUILD SUCCESSFUL!
    echo Testing...
    start "" "dist\KKPharmacy\KKPharmacy.exe"
) else (
    echo BUILD FAILED!
)
pause