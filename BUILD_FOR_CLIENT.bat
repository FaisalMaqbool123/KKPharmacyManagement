@echo off
REM ============================================================
REM KK Pharmacy Management System - Build for Client Distribution
REM Creates a standalone .exe with app icon (no source code)
REM FIXED: Qt platform plugin issue
REM ============================================================

echo.
echo ============================================================
echo   KK Pharmacy - Build Executable for Client
echo ============================================================
echo.

REM Check Python
where python >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Python not found!
    pause
    exit /b 1
)

REM Create/activate virtual environment
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

call venv\Scripts\activate.bat

REM Install required packages
echo.
echo Installing required packages...
pip install PyQt6 reportlab cryptography Pillow python-dotenv schedule pyotp pyinstaller google-auth google-auth-oauthlib google-api-python-client

echo.
echo ============================================================
echo   Building Executable with Icon (This takes 5-10 minutes)...
echo ============================================================
echo.

REM Clean previous builds
if exist dist rmdir /s /q dist
if exist build rmdir /s /q build
if exist KKPharmacy.spec del KKPharmacy.spec

REM Check which icon exists (prefer applogo.ico)
set ICON_PARAM=
if exist "assets\images\applogo.ico" (
    echo Found icon: assets\images\applogo.ico
    set ICON_PARAM=--icon=assets\images\applogo.ico
) else if exist "assets\images\logo.ico" (
    echo Found icon: assets\images\logo.ico
    set ICON_PARAM=--icon=assets\images\logo.ico
) else (
    echo WARNING: No icon file found. Building without custom icon.
)

REM Build with --onedir (folder mode) with proper Qt plugin collection
echo.
echo Building executable with Qt plugins...
echo.

pyinstaller --name="KKPharmacy" ^
    --windowed ^
    --onedir ^
    %ICON_PARAM% ^
    --add-data="assets;assets" ^
    --hidden-import=PyQt6 ^
    --hidden-import=PyQt6.QtWidgets ^
    --hidden-import=PyQt6.QtCore ^
    --hidden-import=PyQt6.QtGui ^
    --hidden-import=PyQt6.QtPrintSupport ^
    --hidden-import=PyQt6.sip ^
    --hidden-import=reportlab.lib.colors ^
    --hidden-import=reportlab.lib.pagesizes ^
    --hidden-import=reportlab.platypus ^
    --hidden-import=reportlab.pdfgen ^
    --hidden-import=PIL.Image ^
    --hidden-import=pyotp ^
    --collect-all=PyQt6 ^
    --collect-submodules=PyQt6 ^
    --collect-data=PyQt6 ^
    --noconfirm ^
    main.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo Build failed!
    pause
    exit /b 1
)

REM Create necessary folders in dist
echo.
echo Setting up distribution folder...
if not exist "dist\KKPharmacy\invoices" mkdir "dist\KKPharmacy\invoices"
if not exist "dist\KKPharmacy\backups" mkdir "dist\KKPharmacy\backups"
if not exist "dist\KKPharmacy\reports" mkdir "dist\KKPharmacy\reports"

REM Copy assets if not already there
if not exist "dist\KKPharmacy\assets\images" mkdir "dist\KKPharmacy\assets\images"
if exist "assets\images\logo.jpeg" copy "assets\images\logo.jpeg" "dist\KKPharmacy\assets\images\" >nul
if exist "assets\images\plogo.jpeg" copy "assets\images\plogo.jpeg" "dist\KKPharmacy\assets\images\" >nul
if exist "assets\images\applogo.jpeg" copy "assets\images\applogo.jpeg" "dist\KKPharmacy\assets\images\" >nul
if exist "assets\images\applogo.ico" copy "assets\images\applogo.ico" "dist\KKPharmacy\assets\images\" >nul

REM Copy config files (if they exist)
if exist ".env" copy ".env" "dist\KKPharmacy\" >nul
if exist "oauth_credentials.json" copy "oauth_credentials.json" "dist\KKPharmacy\" >nul
if exist "token.json" copy "token.json" "dist\KKPharmacy\" >nul

REM Create a README for the client
echo KK Pharmacy Management System > "dist\KKPharmacy\README.txt"
echo. >> "dist\KKPharmacy\README.txt"
echo To run the application: >> "dist\KKPharmacy\README.txt"
echo   Double-click KKPharmacy.exe >> "dist\KKPharmacy\README.txt"
echo. >> "dist\KKPharmacy\README.txt"
echo Default Login: >> "dist\KKPharmacy\README.txt"
echo   Admin Password: admin123 >> "dist\KKPharmacy\README.txt"
echo   User Password: user123 >> "dist\KKPharmacy\README.txt"
echo. >> "dist\KKPharmacy\README.txt"
echo For support, contact the developer. >> "dist\KKPharmacy\README.txt"

REM Create a batch file to run the app (helps with Qt plugin issues)
echo @echo off > "dist\KKPharmacy\RunKKPharmacy.bat"
echo cd /d "%%~dp0" >> "dist\KKPharmacy\RunKKPharmacy.bat"
echo start "" "KKPharmacy.exe" >> "dist\KKPharmacy\RunKKPharmacy.bat"

echo.
echo ============================================================
echo   BUILD COMPLETE!
echo ============================================================
echo.
echo Your client-ready application is at:
echo.
echo   dist\KKPharmacy\
echo.
echo Contents:
echo   - KKPharmacy.exe (main application with icon)
echo   - _internal\ (required Qt plugins and libraries)
echo   - assets\ (images)
echo   - README.txt (instructions)
echo   - RunKKPharmacy.bat (alternative launcher)
echo.
echo TO GIVE TO CLIENT:
echo   1. Zip the entire 'dist\KKPharmacy' folder
echo   2. Send the zip file to your client
echo   3. Client extracts to C:\KKPharmacy (short path recommended)
echo   4. Client runs KKPharmacy.exe
echo.
echo If client gets Qt plugin error, tell them to:
echo   - Extract to C:\KKPharmacy (not in Documents/OneDrive)
echo   - Run RunKKPharmacy.bat instead of the .exe directly
echo.
pause
