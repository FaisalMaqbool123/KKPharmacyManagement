@echo off
REM ============================================================
REM KK Pharmacy - Easy Build Script (No C++ Compiler Required)
REM ============================================================

echo.
echo ============================================================
echo   KK Pharmacy - Easy Build (Pre-built Binaries Only)
echo ============================================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed!
    echo Download from: https://www.python.org/downloads/
    echo IMPORTANT: Check "Add Python to PATH" during installation!
    pause
    exit /b 1
)

echo Python found. Starting build...
echo.

REM Use short temp path to avoid Windows path length issues
set TEMP=C:\Temp
set TMP=C:\Temp
if not exist C:\Temp mkdir C:\Temp

REM Delete old venv if exists
if exist venv (
    echo Removing old virtual environment...
    rmdir /s /q venv
)

echo [1/4] Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

echo.
echo [2/4] Installing packages...
python -m pip install --upgrade pip

REM Install all required packages
echo Installing Pillow...
pip install Pillow

echo Installing PyQt6...
pip install PyQt6

echo Installing reportlab...
pip install reportlab

echo Installing cryptography...
pip install cryptography

echo Installing pyinstaller...
pip install pyinstaller

echo.
echo [3/4] Cleaning old builds...
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build

echo.
echo [4/4] Building executable (single file mode)...
REM Use simple spec with onefile mode to avoid path length issues
pyinstaller --clean --noconfirm --workpath C:\Temp\pybuild --distpath dist KKPharmacy_Simple.spec

if errorlevel 1 (
    echo.
    echo Trying alternative build method...
    pyinstaller --clean --noconfirm --onefile --noconsole --name KKPharmacy --add-data "assets;assets" main.py
)

if errorlevel 1 (
    echo.
    echo ============================================================
    echo   BUILD FAILED!
    echo ============================================================
    echo.
    echo Try these solutions:
    echo   1. Move the project folder to C:\KK (shorter path)
    echo   2. Make sure Python 3.10 or 3.11 is installed
    echo   3. Run this script as Administrator
    echo.
    pause
    exit /b 1
)

REM Cleanup temp build files
if exist C:\Temp\pybuild rmdir /s /q C:\Temp\pybuild

echo.
echo ============================================================
echo   BUILD SUCCESSFUL!
echo ============================================================
echo.
echo Your application is ready at:
echo   dist\KKPharmacy.exe
echo.
echo Copy KKPharmacy.exe to any location to use the app.
echo The database will be created in the same folder as the exe.
echo.

pause
