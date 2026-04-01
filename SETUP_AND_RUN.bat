@echo off
REM ============================================================
REM KK Pharmacy Management System - Setup and Run Script
REM Version: 2.2 (Simplified for Windows)
REM ============================================================

echo.
echo ============================================================
echo   KK Pharmacy Management System - Setup and Run
echo ============================================================
echo.

REM ============================================================
REM STEP 1: Check Python Installation
REM ============================================================
echo [Step 1/5] Checking Python installation...

where python >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Python not found in PATH!
    echo Please install Python and add it to PATH.
    pause
    exit /b 1
)

python --version
echo Python found successfully.
echo.

REM ============================================================
REM STEP 2: Check/Create Virtual Environment
REM ============================================================
echo [Step 2/5] Setting up virtual environment...

if exist venv (
    echo Virtual environment already exists.
) else (
    echo Creating new virtual environment...
    python -m venv venv
    if %ERRORLEVEL% NEQ 0 (
        echo ERROR: Failed to create virtual environment!
        pause
        exit /b 1
    )
    echo Virtual environment created.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo Virtual environment activated.
echo.

REM ============================================================
REM STEP 3: Upgrade pip
REM ============================================================
echo [Step 3/5] Upgrading pip...
python -m pip install --upgrade pip
echo.

REM ============================================================
REM STEP 4: Install Dependencies
REM ============================================================
echo [Step 4/5] Installing dependencies...
echo This may take a few minutes on first run...
echo.

echo Installing PyQt6...
pip install PyQt6

echo Installing reportlab...
pip install reportlab

echo Installing cryptography...
pip install cryptography

echo Installing Pillow...
pip install Pillow

echo Installing python-dotenv...
pip install python-dotenv

echo Installing schedule...
pip install schedule

echo Installing pyotp...
pip install pyotp

echo Installing Google API packages...
pip install google-auth google-auth-oauthlib google-api-python-client

echo.
echo All dependencies installed.
echo.

REM ============================================================
REM STEP 5: Run the Application
REM ============================================================
echo [Step 5/5] Starting KK Pharmacy Management System...
echo.

REM Create necessary directories
if not exist invoices mkdir invoices
if not exist backups mkdir backups
if not exist reports mkdir reports

REM Check if main.py exists
if not exist main.py (
    echo ERROR: main.py not found!
    echo Make sure you are in the pharmacy_management folder.
    pause
    exit /b 1
)

echo ============================================================
echo   Launching Application...
echo ============================================================
echo.

python main.py

echo.
echo Application closed.
pause
