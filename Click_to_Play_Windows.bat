@echo off
setlocal
cd /d "%~dp0"
echo Starting Wild Wing Hunt...
python -m pip install -r requirements.txt
python wild_wing_hunt.py
pause
