@echo off
REM ============================================================
REM KK Pharmacy Launcher - Fixes Qt Plugin Issues
REM ============================================================
cd /d "%~dp0"

REM Set Qt plugin paths
set QT_PLUGIN_PATH=%~dp0_internal\PyQt6\Qt6\plugins
set QT_QPA_PLATFORM_PLUGIN_PATH=%~dp0_internal\PyQt6\Qt6\plugins\platforms

REM Alternative paths (in case structure is different)
if not exist "%QT_PLUGIN_PATH%" (
    set QT_PLUGIN_PATH=%~dp0_internal
    set QT_QPA_PLATFORM_PLUGIN_PATH=%~dp0_internal\platforms
)

REM Start the application
start "" "KKPharmacy.exe"
