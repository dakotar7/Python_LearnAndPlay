@echo off
cd /d "%~dp0"
call conda run -n PythonPowerLab_build python main.py
if errorlevel 1 (
    echo.
    echo Python Power Lab could not start.
    echo Run: conda env create -f environment.yml
    pause
)
