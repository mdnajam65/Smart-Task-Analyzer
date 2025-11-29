#!/usr/bin/env python
import os
import django
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'task_analyzer.settings')
django.setup()

from rest_framework.authtoken.models import Token
from django.contrib.auth.models import User
from django.test import Client

# Get admin user and token
admin = User.objects.get(username='admin')
token, _ = Token.objects.get_or_create(user=admin)

print("=" * 60)
print("FULL INTEGRATION TEST")
print("=" * 60)
print(f"\nAdmin Token: {token.key}")
print(f"Frontend can use this token in localStorage['authToken']")
print("\nTo test frontend-backend integration:")
print("1. Open http://localhost:8001 in browser")
print("2. Open DevTools Console (F12)")
print("3. Paste: localStorage.setItem('authToken', '" + token.key + "')")
print("4. Add some tasks and click 'Analyze'")
print("\nOr test programmatically:")

# Test via Django test client
c = Client()
c.force_login(admin)

# Create some tasks first
from tasks.models import Task

# Clear existing tasks
Task.objects.all().delete()

# Create test tasks
test_tasks_data = [
    {
        'title': 'Deploy to production',
        'description': 'Release version 2.0',
        'due_date': '2025-11-24T14:00:00Z',  # overdue!
        'estimated_hours': 3,
        'importance': 10,
        'priority': 'high',
    },
    {
        'title': 'Fix memory leak',
        'description': 'Application crashing on large datasets',
        'due_date': '2025-11-26T17:00:00Z',
        'estimated_hours': 4,
        'importance': 9,
        'priority': 'high',
    },
    {
        'title': 'Write unit tests',
        'description': 'Increase test coverage',
        'due_date': '2025-12-10T18:00:00Z',
        'estimated_hours': 8,
        'importance': 6,
        'priority': 'medium',
    }
]

for data in test_tasks_data:
    Task.objects.create(user=admin, **data)

print("\n[OK] Created 3 test tasks in database")

# Now analyze via API
print("\n" + "=" * 60)
print("TEST: POST /api/tasks/analyze/ with strategy=fastest-wins")
print("=" * 60)

# Get actual Task objects and convert to dict
tasks = Task.objects.all()
payload = {
    'strategy': 'fastest-wins',
    'tasks': [
        {
            'title': t.title,
            'description': t.description,
            'due_date': t.due_date.isoformat() if t.due_date else None,
            'estimated_hours': t.estimated_hours,
            'importance': t.importance,
            'priority': t.priority,
            'status': t.status
        }
        for t in tasks
    ]
}

resp = c.post('/api/tasks/analyze/', 
              data=json.dumps(payload), 
              content_type='application/json')

if resp.status_code == 200:
    data = json.loads(resp.content)
    print(f"\n✅ Status: {resp.status_code}")
    print(f"Strategy: {data['strategy']}")
    print(f"Total Tasks Analyzed: {data['total_tasks']}")
    print("\nRanked Tasks:")
    for task in data['analyzed_tasks']:
        print(f"\n  Rank {task['rank']}: {task['task']['title']}")
        print(f"    Overall Score: {task['scores']['overall']}/100")
        print(f"    Explanation: {task['explanation']}")
else:
    print(f"\n❌ Status: {resp.status_code}")
    print(f"Error: {resp.content.decode()}")

# Test suggestions API
print("\n" + "=" * 60)
print("TEST: GET /api/tasks/suggest/ (top 3 for today)")
print("=" * 60)

resp = c.get('/api/tasks/suggest/?strategy=deadline-driven&limit=3')

if resp.status_code == 200:
    data = json.loads(resp.content)
    print(f"\n✅ Status: {resp.status_code}")
    print(f"Strategy: {data['strategy']}")
    print(f"Total tasks in system: {data['total_tasks']}")
    
    if data['suggestions']:
        print(f"Top {len(data['suggestions'])} suggestions:")
        for item in data['suggestions']:
            print(f"\n  {item['rank']}. {item['task']['title']}")
            print(f"     Score: {item['scores']['overall']}/100")
            print(f"     Why: {item['why_recommended']}")
    else:
        print("No suggestions available (no saved tasks matching criteria)")
else:
    print(f"\n❌ Status: {resp.status_code}")
    print(f"Error: {resp.content.decode()}")

print("\n" + "=" * 60)
print("✅ INTEGRATION TEST COMPLETE")
print("=" * 60)
