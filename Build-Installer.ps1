# KK Pharmacy Management System - PowerShell Build Script
# Build Windows Installer

param(
    [switch]$Clean,
    [switch]$SkipDependencies
)

$ErrorActionPreference = "Stop"

# Colors
function Write-ColorOutput($ForegroundColor) {
    $fc = $host.UI.RawUI.ForegroundColor
    $host.UI.RawUI.ForegroundColor = $ForegroundColor
    if ($args) {
        Write-Output $args
    }
    $host.UI.RawUI.ForegroundColor = $fc
}

function Write-Success { Write-ColorOutput Green $args }
function Write-Info { Write-ColorOutput Cyan $args }
function Write-Warning { Write-ColorOutput Yellow $args }
function Write-Failure { Write-ColorOutput Red $args }

# Header
Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host "  KK Pharmacy Management System - Build Installer" -ForegroundColor Cyan
Write-Host "============================================================`n" -ForegroundColor Cyan

# Check Python
Write-Info "[1/5] Checking Python installation..."
try {
    $pythonVersion = python --version 2>&1
    Write-Success "   Python found: $pythonVersion"
} catch {
    Write-Failure "   ERROR: Python not found!"
    Write-Host "   Please install Python 3.8+ from https://python.org" -ForegroundColor Yellow
    exit 1
}

# Clean previous builds
if ($Clean) {
    Write-Info "`n[2/5] Cleaning previous builds..."

    $foldersToClean = @("build", "dist", "installer_output")
    foreach ($folder in $foldersToClean) {
        if (Test-Path $folder) {
            Remove-Item -Path $folder -Recurse -Force
            Write-Success "   Removed: $folder"
        }
    }

    $filesToClean = @("*.spec", "*.log")
    foreach ($pattern in $filesToClean) {
        Get-ChildItem -Path . -Filter $pattern | Remove-Item -Force
    }

    Write-Success "   Cleanup complete"
} else {
    Write-Info "`n[2/5] Skipping cleanup (use -Clean to clean builds)"
}

# Install dependencies
if (-not $SkipDependencies) {
    Write-Info "`n[3/5] Installing/Updating dependencies..."

    try {
        python -m pip install --upgrade pip --quiet
        python -m pip install -r requirements.txt --quiet
        Write-Success "   Dependencies installed"
    } catch {
        Write-Warning "   Warning: Some dependencies may have failed to install"
        Write-Host "   Error: $_" -ForegroundColor Yellow
    }
} else {
    Write-Info "`n[3/5] Skipping dependency installation"
}

# Build executable
Write-Info "`n[4/5] Building Windows installer..."
try {
    python build_installer.py

    if ($LASTEXITCODE -eq 0) {
        Write-Success "   Build completed successfully"
    } else {
        Write-Failure "   Build failed with exit code: $LASTEXITCODE"
        exit $LASTEXITCODE
    }
} catch {
    Write-Failure "   Build failed: $_"
    exit 1
}

# Check output
Write-Info "`n[5/5] Verifying build output..."

$installerPath = "installer_output\KKPharmacy_Setup_v1.0.0.exe"
$exePath = "dist\KKPharmacy\KKPharmacy.exe"

if (Test-Path $installerPath) {
    $size = (Get-Item $installerPath).Length / 1MB
    Write-Success "   ✓ Installer created: $installerPath"
    Write-Info "     Size: $([math]::Round($size, 2)) MB"
} elseif (Test-Path $exePath) {
    Write-Warning "   ⚠ Executable created but installer not found"
    Write-Info "     You may need to install Inno Setup and run the script again"
    Write-Info "     Download from: https://jrsoftware.org/isdl.php"
} else {
    Write-Failure "   ✗ Build output not found"
    exit 1
}

# Summary
Write-Host "`n============================================================" -ForegroundColor Green
Write-Host "  Build Complete!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green

if (Test-Path $installerPath) {
    Write-Host "`nYour installer is ready:" -ForegroundColor Cyan
    Write-Host "  → $installerPath`n" -ForegroundColor Yellow
    Write-Host "You can now distribute this file to Windows users!`n" -ForegroundColor Green

    # Open folder
    $openFolder = Read-Host "Open installer folder? (y/n)"
    if ($openFolder -eq 'y' -or $openFolder -eq 'Y') {
        explorer installer_output
    }
} else {
    Write-Host "`nNext steps:" -ForegroundColor Yellow
    Write-Host "  1. Install Inno Setup from: https://jrsoftware.org/isdl.php"
    Write-Host "  2. Run this script again`n"
}

Write-Host "For detailed instructions, see: WINDOWS_BUILD_GUIDE.md`n" -ForegroundColor Cyan
