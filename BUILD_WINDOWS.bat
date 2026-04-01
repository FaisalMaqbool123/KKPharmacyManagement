@echo off
REM KK Pharmacy - Windows Build Script
REM Run this from the folder where you extracted the source code

echo ==============================================
echo KK Pharmacy - Windows Build Script
echo ==============================================
echo.

REM Get the directory where this batch file is located
cd /d "%~dp0"
echo Working directory: %CD%
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.10+ from https://python.org
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo Python found:
python --version
echo.

REM Create virtual environment if not exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment
        pause
        exit /b 1
    )
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo.
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo.
echo Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

REM Install PyInstaller
echo.
echo Installing PyInstaller...
pip install pyinstaller
if errorlevel 1 (
    echo ERROR: Failed to install PyInstaller
    pause
    exit /b 1
)

REM Clean previous builds
echo.
echo Cleaning previous builds...
if exist "build" rmdir /s /q build
if exist "dist" rmdir /s /q dist
if exist "installer_output" rmdir /s /q installer_output

REM Build with PyInstaller using python -m to avoid PATH issues
echo.
echo ==============================================
echo Building executable (5-10 minutes)...
echo ==============================================
echo.

python -m PyInstaller KKPharmacy.spec --clean --noconfirm

if errorlevel 1 (
    echo.
    echo ==============================================
    echo BUILD FAILED!
    echo ==============================================
    echo.
    echo Trying alternative build method...
    echo.
    
    python -m PyInstaller --name=KKPharmacy --windowed --onedir --icon=assets\images\applogo.ico --add-data "assets;assets" --add-data "oauth_credentials.json;." --add-data "token.json;." main.py --clean --noconfirm
    
    if errorlevel 1 (
        echo.
        echo Alternative build also failed!
        pause
        exit /b 1
    )
)

REM Check if build was successful
if not exist "dist\KKPharmacy\KKPharmacy.exe" (
    echo.
    echo ERROR: Build completed but KKPharmacy.exe not found!
    pause
    exit /b 1
)

REM Copy additional files to dist folder
echo.
echo Copying additional files...
copy /Y oauth_credentials.json dist\KKPharmacy\ >nul 2>&1
copy /Y token.json dist\KKPharmacy\ >nul 2>&1
copy /Y KKPharmacy_Installer.iss dist\KKPharmacy\ >nul 2>&1

REM Also copy to root for Inno Setup
copy /Y oauth_credentials.json dist\ >nul 2>&1
copy /Y token.json dist\ >nul 2>&1

REM Create installer output directory
if not exist "installer_output" mkdir installer_output

echo.
echo ==============================================
echo BUILD SUCCESSFUL!
echo ==============================================
echo.
echo Output location: %CD%\dist\KKPharmacy\
echo.
echo Next steps:
echo   1. Open Inno Setup
echo   2. File ^> Open ^> select "KKPharmacy_Installer.iss" from this folder
echo   3. Build ^> Compile (or press Ctrl+F9)
echo   4. Installer will be created in "installer_output" folder
echo.
echo Or test the application directly:
echo   dist\KKPharmacy\KKPharmacy.exe
echo.
pause
