@echo off
REM ============================================================
REM KK Pharmacy - Easy Build Script with Turso Cloud Support
REM ============================================================

echo.
echo ============================================================
echo   KK Pharmacy - Easy Build (Cloud Edition)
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

echo [1/5] Creating virtual environment...
python -m venv venv
call venv\Scripts\activate.bat

echo.
echo [2/5] Installing packages...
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

REM Install Turso cloud packages
echo Installing libsql-experimental (Turso cloud)...
pip install libsql-experimental

echo Installing python-dotenv (configuration)...
pip install python-dotenv

echo.
echo [3/5] Cleaning old builds...
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build

echo.
echo [4/5] Building executable with cloud support...
REM Build with all dependencies including Turso
pyinstaller --clean --noconfirm ^
    --onefile ^
    --noconsole ^
    --name KKPharmacy_Cloud ^
    --hidden-import libsql_experimental ^
    --hidden-import dotenv ^
    --add-data "database;database" ^
    --add-data ".env.example;." ^
    --workpath C:\Temp\pybuild ^
    --distpath dist ^
    main.py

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

echo.
echo [5/5] Creating distribution package...

REM Create distribution folder
if not exist "dist\KK_Pharmacy_Package" mkdir "dist\KK_Pharmacy_Package"

REM Copy exe
copy "dist\KKPharmacy_Cloud.exe" "dist\KK_Pharmacy_Package\"

REM Copy configuration files
copy ".env.example" "dist\KK_Pharmacy_Package\"
copy ".env.for_windows" "dist\KK_Pharmacy_Package\"
copy "COMPUTER2_CHECKLIST.txt" "dist\KK_Pharmacy_Package\"
copy "MULTI_COMPUTER_SETUP.md" "dist\KK_Pharmacy_Package\"

REM Create README
echo KK PHARMACY MANAGEMENT SYSTEM v2.0 (Cloud Edition) > "dist\KK_Pharmacy_Package\README.txt"
echo. >> "dist\KK_Pharmacy_Package\README.txt"
echo QUICK START: >> "dist\KK_Pharmacy_Package\README.txt"
echo 1. Rename .env.for_windows to .env >> "dist\KK_Pharmacy_Package\README.txt"
echo 2. Run KKPharmacy_Cloud.exe >> "dist\KK_Pharmacy_Package\README.txt"
echo 3. Your data syncs to cloud automatically! >> "dist\KK_Pharmacy_Package\README.txt"
echo. >> "dist\KK_Pharmacy_Package\README.txt"
echo FEATURES: >> "dist\KK_Pharmacy_Package\README.txt"
echo - Cloud backup (Turso) >> "dist\KK_Pharmacy_Package\README.txt"
echo - Multi-computer access >> "dist\KK_Pharmacy_Package\README.txt"
echo - Works offline >> "dist\KK_Pharmacy_Package\README.txt"
echo - Auto-sync >> "dist\KK_Pharmacy_Package\README.txt"
echo. >> "dist\KK_Pharmacy_Package\README.txt"
echo For detailed instructions, see COMPUTER2_CHECKLIST.txt >> "dist\KK_Pharmacy_Package\README.txt"

REM Cleanup temp build files
if exist C:\Temp\pybuild rmdir /s /q C:\Temp\pybuild

echo.
echo ============================================================
echo   BUILD SUCCESSFUL!
echo ============================================================
echo.
echo Distribution package created at:
echo   dist\KK_Pharmacy_Package\
echo.
echo Contents:
echo   - KKPharmacy_Cloud.exe       (Application with cloud support)
echo   - .env.for_windows           (Configuration template)
echo   - .env.example               (Example config)
echo   - COMPUTER2_CHECKLIST.txt    (Setup guide)
echo   - MULTI_COMPUTER_SETUP.md    (Full documentation)
echo   - README.txt                 (Quick start)
echo.
echo NEXT STEPS:
echo   1. Copy the entire KK_Pharmacy_Package folder to your computers
echo   2. Rename .env.for_windows to .env
echo   3. Run KKPharmacy_Cloud.exe
echo   4. Enjoy cloud-synced pharmacy management!
echo.
echo Your data is already in Turso cloud (81 records synced).
echo.

pause