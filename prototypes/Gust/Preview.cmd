@echo off
cd /d "%~dp0"
python preview_app.py
if errorlevel 1 pause
