@echo off
echo Starting Biometric Voting System...
python main.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo System exited with an error.
    echo Check that all dependencies are installed: pip install -r requirements.txt
)
pause
