@echo off
setlocal
cd /d "%~dp0"
echo ================================================
echo ITServiceLK Image Converter - First-time setup
echo ================================================
where py >nul 2>nul
if errorlevel 1 (
    echo Python launcher was not found.
    echo Install Python 3.12 or newer from https://www.python.org/downloads/
    echo Make sure to select "Add Python to PATH".
    pause
    exit /b 1
)
if not exist "venv\Scripts\python.exe" (
    echo Creating local Python environment...
    py -3 -m venv venv
    if errorlevel 1 (
        echo Could not create virtual environment. Check your Python installation.
        pause
        exit /b 1
    )
)
echo Installing required packages...
venv\Scripts\python.exe -m pip install --upgrade pip
venv\Scripts\python.exe -m pip install -r requirements.txt
if errorlevel 1 (
    echo Package installation failed. Check your internet connection and try again.
    pause
    exit /b 1
)
echo.
echo Setup completed. Starting the application...
venv\Scripts\python.exe main.py
if errorlevel 1 (
    echo The application closed with an error.
    pause
)
endlocal
