@echo off
cd /d "%~dp0"
echo Setting up ITServiceLK Image Converter...
py -3 -m venv venv
if errorlevel 1 goto fail
call venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 goto fail
echo.
echo Setup complete. Launching app...
python main.py
pause
exit /b 0
:fail
echo Setup failed. Please ensure Python 3 is installed and the py launcher is available.
pause
exit /b 1
