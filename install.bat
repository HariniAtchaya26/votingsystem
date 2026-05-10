@echo off
echo ============================================
echo   Biometric Voting System - Setup
echo ============================================
echo.
echo Step 1: Installing Python dependencies...
pip install -r requirements.txt
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo ERROR: Failed to install dependencies.
    echo Make sure Python is installed and 'pip' is in your PATH.
    pause
    exit /b 1
)
echo.
echo Step 2: Setting up database...
python setup_database.py
echo.
echo ============================================
echo   Setup complete!
echo ============================================
echo.
echo 1. Plug in the R307 fingerprint sensor via USB
echo 2. Windows should auto-install the driver
echo 3. If sensor is not detected, install the CP210x
echo    driver from: https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers
echo.
echo To start the system, run: run.bat
echo.
pause
