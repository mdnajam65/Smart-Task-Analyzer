@echo off
REM START TASK ANALYZER BACKEND
REM This script MUST run with venv Python activated

setlocal enabledelayedexpansion

echo.
echo ============================================================
echo Task Analyzer - Backend Server
echo ============================================================
echo.

REM Get the directory where this batch file is located
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

REM Check if venv exists
if not exist "venv\Scripts\activate.bat" (
    echo ERROR: Virtual environment not found!
    echo Please create it first with: python -m venv venv
    echo Then install requirements: venv\Scripts\pip install -r requirements.txt
    pause
    exit /b 1
)

REM Activate venv and run server
echo Activating virtual environment...
call venv\Scripts\activate.bat

echo.
echo Starting Django development server...
echo Server will run on: http://localhost:8000
echo API endpoint: http://localhost:8000/api/tasks/analyze/
echo.
echo Keep this window open while using the application
echo Press Ctrl+C to stop the server
echo.

REM Run with explicit venv python
"%cd%\venv\Scripts\python.exe" manage.py runserver 8000

pause
