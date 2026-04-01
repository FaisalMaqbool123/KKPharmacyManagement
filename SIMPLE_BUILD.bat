@echo off
echo ============================================================
echo   KK Pharmacy - SIMPLE REBUILD
echo ============================================================
echo.

cd /d "%~dp0"

echo Step 1: Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Step 2: Installing packages...
pip install PyQt6==6.6.1
pip install reportlab==4.0.9
pip install cryptography==42.0.2
pip install pyinstaller>=6.0.0

echo.
echo Step 3: Cleaning old build...
rmdir /s /q dist 2>nul
rmdir /s /q build 2>nul

echo.
echo Step 4: Building application...
pyinstaller --noconfirm --onedir --windowed --name KKPharmacy --collect-all PyQt6 --collect-all reportlab --collect-all cryptography --hidden-import PyQt6 --hidden-import PyQt6.QtCore --hidden-import PyQt6.QtGui --hidden-import PyQt6.QtWidgets --hidden-import PyQt6.sip main.py

echo.
if exist "dist\KKPharmacy\KKPharmacy.exe" (
    echo ============================================================
    echo   BUILD SUCCESSFUL!
    echo ============================================================
    echo.
    echo   Testing application now...
    start "" "dist\KKPharmacy\KKPharmacy.exe"
) else (
    echo BUILD FAILED!
)

pause
