#!/usr/bin/env python
import subprocess
import sys

result = subprocess.run([
    'python',
    'manage.py',
    'runserver',
    '8000',
    '--noreload'
], capture_output=True, text=True, cwd=r'C:\Users\mohdn\Desktop\Task_Analyser\backend')

print("STDOUT:")
print(result.stdout)
print("\nSTDERR:")
print(result.stderr)
print("\nReturn code:", result.returncode)
