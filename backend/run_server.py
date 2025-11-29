#!/usr/bin/env python
import os
import sys
import django
from django.core.management import execute_from_command_line

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "task_analyzer.settings")
    
    # Setup Django
    django.setup()
    
    # Now run the server
    print("Starting Django development server on http://127.0.0.1:8000/")
    sys.argv = ["manage.py", "runserver", "0.0.0.0:8000", "--noreload"]
    execute_from_command_line(sys.argv)
