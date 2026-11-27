@echo off
setlocal
cd /d "%~dp0"
if not exist "venv\Scripts\python.exe" (
    echo Please run setup.bat first.
    pause
    exit /b 1
)
echo Installing PyInstaller...
venv\Scripts\python.exe -m pip install pyinstaller
if errorlevel 1 (
    echo PyInstaller installation failed.
    pause
    exit /b 1
)
echo Building Windows executable...
venv\Scripts\pyinstaller.exe --noconfirm --clean --windowed --name ITServiceLK-ImageConverter --add-data "app;app" main.py
if errorlevel 1 (
    echo Build failed.
    pause
    exit /b 1
)
echo.
echo Build completed. Find the application in the dist folder.
pause
endlocal
