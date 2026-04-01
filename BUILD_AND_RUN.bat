@echo off
REM ============================================================
REM KK Pharmacy Management System - Build and Run Script
REM ============================================================
echo.
echo ============================================================
echo   KK Pharmacy Management System - Build Script
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/7] Setting up virtual environment...
if not exist venv (
    echo Creating new virtual environment...
    python -m venv venv
)
call venv\Scripts\activate.bat

echo.
echo [2/7] Installing dependencies...
python -m pip install --upgrade pip >nul 2>&1
pip install PyQt6 reportlab cryptography pyinstaller >nul 2>&1

echo.
echo [3/7] Cleaning previous builds...
if exist dist rmdir /s /q dist 2>nul
if exist build rmdir /s /q build 2>nul

echo.
echo [4/7] Building executable...
pyinstaller --clean --noconfirm ^
    --name "KKPharmacy" ^
    --windowed ^
    --onedir ^
    --collect-all PyQt6 ^
    --add-data "ui;ui" ^
    --add-data "database;database" ^
    --add-data "services;services" ^
    --add-data "security;security" ^
    --add-data "utils;utils" ^
    --add-data "assets;assets" ^
    --hidden-import "PyQt6" ^
    --hidden-import "PyQt6.QtCore" ^
    --hidden-import "PyQt6.QtGui" ^
    --hidden-import "PyQt6.QtWidgets" ^
    --hidden-import "PyQt6.sip" ^
    main.py

if errorlevel 1 (
    echo.
    echo ERROR: Build failed!
    pause
    exit /b 1
)

echo.
echo [5/7] Creating folders and copying files...

REM Create necessary folders
mkdir "dist\KKPharmacy\invoices" 2>nul
mkdir "dist\KKPharmacy\backups" 2>nul
mkdir "dist\KKPharmacy\assets\images" 2>nul

REM Copy database if exists
if exist pharmacy.db (
    copy "pharmacy.db" "dist\KKPharmacy\" >nul
    echo Database copied.
)

REM Copy logo files
if exist "assets\images\plogo.jpg" (
    copy "assets\images\plogo.jpg" "dist\KKPharmacy\assets\images\" >nul
    echo plogo.jpg copied (for invoices).
)
if exist "assets\images\plogo.jpeg" (
    copy "assets\images\plogo.jpeg" "dist\KKPharmacy\assets\images\" >nul
    echo plogo.jpeg copied (for invoices).
)
if exist "assets\images\plogo.png" (
    copy "assets\images\plogo.png" "dist\KKPharmacy\assets\images\" >nul
    echo plogo.png copied (for invoices).
)
if exist "assets\images\logo.jpeg" (
    copy "assets\images\logo.jpeg" "dist\KKPharmacy\assets\images\" >nul
    echo logo.jpeg copied (for login).
)
if exist "assets\images\logo.jpg" (
    copy "assets\images\logo.jpg" "dist\KKPharmacy\assets\images\" >nul
    echo logo.jpg copied (for login).
)
if exist "assets\images\logo.png" (
    copy "assets\images\logo.png" "dist\KKPharmacy\assets\images\" >nul
    echo logo.png copied (for login).
)

echo.
echo [6/7] Build complete!
echo.
echo ============================================================
echo   BUILD SUCCESSFUL!
echo ============================================================
echo.
echo Executable location: dist\KKPharmacy\KKPharmacy.exe
echo.

echo [7/7] Do you want to run the application now?
set /p RUN_APP="Press Y to run, any other key to exit: "
if /i "%RUN_APP%"=="Y" (
    echo.
    echo Starting KK Pharmacy...
    start "" "dist\KKPharmacy\KKPharmacy.exe"
)

echo.
echo Done!
pause
