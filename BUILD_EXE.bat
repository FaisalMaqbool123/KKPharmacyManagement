@echo off
REM ============================================================
REM KK Pharmacy Management System - Build Executable
REM This creates a standalone .exe file
REM ============================================================

echo.
echo ============================================================
echo   Building KK Pharmacy Executable (.exe)
echo ============================================================
echo.

REM Check if virtual environment exists
if not exist venv (
    echo ERROR: Virtual environment not found!
    echo Please run SETUP_AND_RUN.bat first to set up the environment.
    pause
    exit /b 1
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install PyInstaller if not installed
echo Installing PyInstaller...
pip install pyinstaller

echo.
echo Building executable...
echo This may take 5-10 minutes...
echo.

REM Build the executable
pyinstaller --name="KKPharmacy" ^
    --windowed ^
    --onedir ^
    --icon=assets/images/logo.ico ^
    --add-data="assets;assets" ^
    --add-data="pharmacy.db;." ^
    --add-data=".env;." ^
    --hidden-import=PyQt6 ^
    --hidden-import=PyQt6.QtWidgets ^
    --hidden-import=PyQt6.QtCore ^
    --hidden-import=PyQt6.QtGui ^
    --hidden-import=reportlab ^
    --hidden-import=reportlab.lib ^
    --hidden-import=reportlab.platypus ^
    --hidden-import=PIL ^
    --hidden-import=pyotp ^
    --collect-all=PyQt6 ^
    --noconfirm ^
    main.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ============================================================
    echo   BUILD FAILED!
    echo ============================================================
    echo.
    echo Try running with simpler options:
    echo   pyinstaller --onedir --windowed --name=KKPharmacy main.py
    echo.
    pause
    exit /b 1
)

echo.
echo ============================================================
echo   BUILD SUCCESSFUL!
echo ============================================================
echo.
echo Your executable is located at:
echo   dist\KKPharmacy\KKPharmacy.exe
echo.
echo To run the application:
echo   1. Go to the 'dist\KKPharmacy' folder
echo   2. Double-click 'KKPharmacy.exe'
echo.
echo To distribute to other computers:
echo   1. Copy the entire 'dist\KKPharmacy' folder
echo   2. The .exe and all required files are inside
echo.
pause
