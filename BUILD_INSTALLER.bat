@echo off
REM KK Pharmacy Management System - Build Installer Script for Windows
REM This script builds a standalone installer for Windows

echo ============================================================
echo   KK Pharmacy Management System - Build Installer
echo ============================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://python.org
    pause
    exit /b 1
)

echo [1/4] Checking dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo [2/4] Running build script...
python build_installer.py

echo.
echo ============================================================
echo   Build Process Complete
echo ============================================================
echo.
echo Check the 'installer_output' folder for the installer.
echo.
pause
