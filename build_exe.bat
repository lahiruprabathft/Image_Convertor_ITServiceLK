@echo off
cd /d "%~dp0"
call venv\Scripts\activate.bat
pip install pyinstaller
pyinstaller --noconfirm --clean --windowed --name ITServiceLK-ImageConverter main.py
pause
