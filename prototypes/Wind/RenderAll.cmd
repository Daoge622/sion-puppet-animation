@echo off
cd /d "%~dp0"
python render.py wide
if errorlevel 1 goto end
python render.py film
if errorlevel 1 goto end
python render.py alpha
if errorlevel 1 goto end
python render.py inspect
if errorlevel 1 goto end
python verify.py
python mattes.py
:end
pause
