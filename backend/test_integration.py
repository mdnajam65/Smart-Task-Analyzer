#!/usr/bin/env python
import os
import django
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'task_analyzer.settings')
django.setup()

from rest_framework.authtoken.models import Token
from django.contrib.auth.models import User
from django.test import Client
from tasks.models import Task

# Get admin
admin = User.objects.get(username='admin')
token, _ = Token.objects.get_or_create(user=admin)

print("="*60)
print("FULL INTEGRATION TEST - BACKEND API")
print("="*60)
print(f"\nAdmin Token: {token.key}")
print("Frontend localStorage['authToken'] = '" + token.key + "'")

# Create test client
c = Client()
c.force_login(admin)

# Clear and create tasks
Task.objects.all().delete()

test_tasks_data = [
    {
        'title': 'Deploy to production',
        'description': 'Release version 2.0',
        'due_date': '2025-11-24T14:00:00Z',
        'estimated_hours': 3,
        'importance': 10,
        'priority': 'high',
    },
    {
        'title': 'Fix memory leak',
        'description': 'Application crashing',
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

print("\n[OK] Created 3 test tasks")

# Test 1: Analyze
print("\n" + "="*60)
print("TEST 1: POST /api/tasks/analyze/ (fastest-wins strategy)")
print("="*60)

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

resp = c.post('/api/tasks/analyze/', data=json.dumps(payload), content_type='application/json')
print(f"Status Code: {resp.status_code}")

if resp.status_code == 200:
    data = json.loads(resp.content)
    print(f"Strategy: {data['strategy']}")
    print(f"Tasks Analyzed: {data['total_tasks']}")
    for task in data['analyzed_tasks'][:2]:  # Show first 2
        print(f"\n  Rank {task['rank']}: {task['task']['title']}")
        print(f"    Score: {task['scores']['overall']}")
        print(f"    Effort: {task['scores']['effort']}")
else:
    print(f"Error: {resp.content.decode()[:200]}")

# Test 2: Suggest
print("\n" + "="*60)
print("TEST 2: GET /api/tasks/suggest/ (deadline-driven)")
print("="*60)

resp = c.get('/api/tasks/suggest/?strategy=deadline-driven')
print(f"Status Code: {resp.status_code}")

if resp.status_code == 200:
    data = json.loads(resp.content)
    print(f"Total tasks: {data['total_tasks']}")
    if data['suggestions']:
        print(f"Suggestions returned: {len(data['suggestions'])}")
        for item in data['suggestions'][:2]:
            print(f"  {item['rank']}. {item['task']['title']} (score: {item['scores']['overall']})")
    else:
        print("No suggestions (tasks don't match filter criteria)")
else:
    print(f"Error: {resp.content.decode()[:200]}")

print("\n" + "="*60)
print("[OK] INTEGRATION TEST COMPLETE")
print("="*60)
