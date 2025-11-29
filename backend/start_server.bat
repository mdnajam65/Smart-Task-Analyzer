@echo off
cd /d C:\Users\mohdn\Desktop\Task_Analyser\backend
call venv\Scripts\activate.bat
python manage.py runserver 8000 --noreload 2>&1
pause
