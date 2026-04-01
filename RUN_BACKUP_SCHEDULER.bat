@echo off
REM ============================================================
REM KK Pharmacy - Backup Scheduler Service
REM Runs automatic backups daily at 12:00 AM
REM ============================================================
echo.
echo ============================================================
echo   KK Pharmacy - Automatic Backup Scheduler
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

REM Activate virtual environment if exists
if exist venv\Scripts\activate.bat (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
)

REM Install schedule library if not present
pip show schedule >nul 2>&1
if errorlevel 1 (
    echo Installing schedule library...
    pip install schedule
)

REM Install Google API libraries if not present
pip show google-auth >nul 2>&1
if errorlevel 1 (
    echo Installing Google API libraries...
    pip install google-auth google-auth-oauthlib google-api-python-client
)

echo.
echo ============================================================
echo   Backup Scheduler Configuration
echo ============================================================
echo.
echo   Database: pharmacy.db
echo   Backup Time: 12:00 AM (Midnight)
echo   Retention: 7 days
echo   Google Drive Folder: Configured
echo.
echo ============================================================
echo.
echo Starting backup scheduler...
echo Backups will run automatically at 12:00 AM daily.
echo.
echo NOTE: Keep this window open for scheduled backups to work.
echo       Press Ctrl+C to stop the scheduler.
echo.
echo ============================================================
echo.

python run_backup_service.py

pause
