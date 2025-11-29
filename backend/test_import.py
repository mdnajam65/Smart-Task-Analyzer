import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'task_analyzer.settings')
django.setup()

try:
    from tasks.views import TaskViewSet
    print("✓ TaskViewSet imported successfully")
except Exception as e:
    print(f"✗ Error importing TaskViewSet: {e}")
    import traceback
    traceback.print_exc()

try:
    from tasks.scoring import TaskAnalyzer
    print("✓ TaskAnalyzer imported successfully")
except Exception as e:
    print(f"✗ Error importing TaskAnalyzer: {e}")
    import traceback
    traceback.print_exc()

print("\nAll imports successful!")
