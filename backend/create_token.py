#!/usr/bin/env python3
import os
import sys
import django

# Ensure DJANGO_SETTINGS_MODULE points to the project settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'task_analyzer.settings')
try:
    django.setup()
except Exception as e:
    print('Django setup error:', e)
    sys.exit(1)

from django.contrib.auth import get_user_model
User = get_user_model()

username = 'devuser'
email = 'dev@example.com'
password = 'password123'

u, created = User.objects.get_or_create(username=username, defaults={'email': email})
if created:
    u.set_password(password)
    u.is_staff = True
    u.is_superuser = True
    u.save()

try:
    from rest_framework.authtoken.models import Token
except Exception as exc:
    print('Token unavailable:', exc)
    print('User created/exists:', username)
    print('Password:', password)
    sys.exit(0)

token, _ = Token.objects.get_or_create(user=u)
print('USER:', username)
print('PASSWORD:', password)
print('TOKEN:', token.key)
