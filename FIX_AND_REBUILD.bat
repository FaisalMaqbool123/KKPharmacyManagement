@echo off
echo ============================================================
echo   KK Pharmacy - REBUILD WITH PyQt6 FIX
echo ============================================================
echo.

cd /d "%~dp0"

echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Installing PyQt6 properly...
pip install PyQt6==6.6.1 PyQt6-Qt6==6.6.1 PyQt6-sip==13.6.0

echo.
echo Cleaning old build...
rmdir /s /q dist 2>nul
rmdir /s /q build 2>nul

echo.
echo Building application with PyQt6 included...
pyinstaller --clean --noconfirm --onedir --windowed --name KKPharmacy ^
    --collect-all PyQt6 ^
    --collect-all reportlab ^
    --collect-all cryptography ^
    --hidden-import PyQt6 ^
    --hidden-import PyQt6.QtCore ^
    --hidden-import PyQt6.QtGui ^
    --hidden-import PyQt6.QtWidgets ^
    --hidden-import PyQt6.QtPrintSupport ^
    --hidden-import PyQt6.sip ^
    main.py

echo.
echo ============================================================
if exist "dist\KKPharmacy\KKPharmacy.exe" (
    echo   BUILD SUCCESSFUL!
    echo.
    echo   Now test the application:
    echo   1. Go to: dist\KKPharmacy
    echo   2. Double-click: KKPharmacy.exe
    echo.
    echo   If it works, run installer_setup.iss to create installer
    echo ============================================================
) else (
    echo   BUILD FAILED!
    echo   Check the error messages above
    echo ============================================================
)

pause
