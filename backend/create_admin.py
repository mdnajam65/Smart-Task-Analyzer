import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'task_analyzer.settings')
django.setup()

from django.contrib.auth.models import User

# Delete existing admin user if it exists
User.objects.filter(username='admin').delete()

# Create new admin user
admin = User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
print('✓ Admin superuser created successfully!')
print(f'  Username: admin')
print(f'  Password: admin123')
print(f'  Email: admin@example.com')
print(f'\nAccess admin panel at: http://localhost:8000/admin/')
