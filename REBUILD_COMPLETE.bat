@echo off
echo ============================================================
echo   KK Pharmacy - COMPLETE REBUILD (PyQt6 Fix v2)
echo ============================================================
echo.

cd /d "%~dp0"

echo Step 1: Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Step 2: Reinstalling all packages fresh...
pip uninstall PyQt6 PyQt6-Qt6 PyQt6-sip -y 2>nul
pip install PyQt6==6.6.1
pip install reportlab==4.0.9
pip install cryptography==42.0.2
pip install pyinstaller>=6.0.0

echo.
echo Step 3: Cleaning old build files...
rmdir /s /q dist 2>nul
rmdir /s /q build 2>nul
del /q *.spec 2>nul

echo.
echo Step 4: Finding PyQt6 location...
for /f "tokens=*" %%i in ('python -c "import PyQt6; print(PyQt6.__path__[0])"') do set PYQT6_PATH=%%i
echo PyQt6 found at: %PYQT6_PATH%

echo.
echo Step 5: Building with all PyQt6 files included...
pyinstaller --noconfirm --onedir --windowed --name KKPharmacy ^
    --add-data "%PYQT6_PATH%;PyQt6" ^
    --hidden-import PyQt6 ^
    --hidden-import PyQt6.QtCore ^
    --hidden-import PyQt6.QtGui ^
    --hidden-import PyQt6.QtWidgets ^
    --hidden-import PyQt6.QtPrintSupport ^
    --hidden-import PyQt6.sip ^
    --collect-all PyQt6 ^
    --collect-binaries PyQt6 ^
    --collect-data PyQt6 ^
    --collect-submodules PyQt6 ^
    --collect-all reportlab ^
    --collect-all cryptography ^
    main.py

echo.
echo ============================================================
if exist "dist\KKPharmacy\KKPharmacy.exe" (
    echo   BUILD SUCCESSFUL!
    echo.
    echo   Testing application...
    echo   Please check if the application opens correctly.
    echo.
    start "" "dist\KKPharmacy\KKPharmacy.exe"
    echo.
    echo   If it works, close this window and run installer_setup.iss
    echo ============================================================
) else (
    echo   BUILD FAILED! Check errors above.
    echo ============================================================
)

pause
