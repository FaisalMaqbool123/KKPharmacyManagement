@echo off
echo ============================================================
echo   KK Pharmacy - FINAL FIX (Complete DLL Bundle)
echo ============================================================
echo.

cd /d "%~dp0"

echo Step 1: Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Step 2: Complete reinstall of PyQt6...
pip uninstall PyQt6 PyQt6-Qt6 PyQt6-sip -y
pip install PyQt6==6.5.0

echo.
echo Step 3: Cleaning old builds...
rmdir /s /q dist 2>nul
rmdir /s /q build 2>nul
del *.spec 2>nul

echo.
echo Step 4: Building with explicit paths...
pyinstaller --noconfirm ^
    --onedir ^
    --windowed ^
    --name KKPharmacy ^
    --collect-all PyQt6 ^
    --paths=venv\Lib\site-packages\PyQt6 ^
    --paths=venv\Lib\site-packages\PyQt6\Qt6\bin ^
    --paths=venv\Lib\site-packages\PyQt6\Qt6\plugins ^
    --add-binary "venv\Lib\site-packages\PyQt6\Qt6\bin\*.dll;PyQt6\Qt6\bin" ^
    --add-binary "venv\Lib\site-packages\PyQt6\Qt6\plugins\*;PyQt6\Qt6\plugins" ^
    main.py

echo.
echo Step 5: Copying Visual C++ runtime DLLs...
xcopy "%WINDIR%\System32\msvcp140.dll" "dist\KKPharmacy\" /Y 2>nul
xcopy "%WINDIR%\System32\vcruntime140.dll" "dist\KKPharmacy\" /Y 2>nul
xcopy "%WINDIR%\System32\vcruntime140_1.dll" "dist\KKPharmacy\" /Y 2>nul

echo.
if exist "dist\KKPharmacy\KKPharmacy.exe" (
    echo ============================================================
    echo   BUILD COMPLETE!
    echo ============================================================
    echo.
    echo If the exe still fails with DLL errors:
    echo 1. Install VC++ Redistributable: https://aka.ms/vs/17/release/vc_redist.x64.exe
    echo 2. Run this bat file again
    echo.
    echo Testing executable...
    start "" "dist\KKPharmacy\KKPharmacy.exe"
) else (
    echo BUILD FAILED!
)
pause