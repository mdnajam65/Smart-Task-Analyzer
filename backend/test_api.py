#!/usr/bin/env python
import os
import django
import json
import requests

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'task_analyzer.settings')
django.setup()

token = "be512348beb43b7d54f78b771a58213d2107efe0"
headers = {"Authorization": f"Token {token}", "Content-Type": "application/json"}

# Test 1: GET /api/tasks/
print("=" * 60)
print("TEST 1: GET /api/tasks/")
print("=" * 60)
resp = requests.get("http://localhost:8000/api/tasks/", headers=headers)
print(f"Status: {resp.status_code}")
print(json.dumps(resp.json(), indent=2))

# Test 2: POST /api/tasks/analyze/
print("\n" + "=" * 60)
print("TEST 2: POST /api/tasks/analyze/")
print("=" * 60)
payload = {
    "strategy": "smart-balance",
    "tasks": [
        {
            "title": "Fix critical bug",
            "description": "Production bug causing crashes",
            "due_date": "2025-11-28T10:00:00Z",
            "estimated_hours": 2,
            "importance": 9,
            "priority": "high",
            "status": "pending"
        },
        {
            "title": "Update documentation",
            "description": "Complete API documentation",
            "due_date": "2025-12-05T18:00:00Z",
            "estimated_hours": 4,
            "importance": 5,
            "priority": "medium",
            "status": "pending"
        },
        {
            "title": "Code review",
            "description": "Review PR #42",
            "due_date": "2025-11-25T15:00:00Z",
            "estimated_hours": 1,
            "importance": 7,
            "priority": "high",
            "status": "pending"
        }
    ]
}
resp = requests.post("http://localhost:8000/api/tasks/analyze/", json=payload, headers=headers)
print(f"Status: {resp.status_code}")
print(json.dumps(resp.json(), indent=2))

# Test 3: GET /api/tasks/suggest/
print("\n" + "=" * 60)
print("TEST 3: GET /api/tasks/suggest/")
print("=" * 60)
resp = requests.get("http://localhost:8000/api/tasks/suggest/?strategy=smart-balance", headers=headers)
print(f"Status: {resp.status_code}")
print(json.dumps(resp.json(), indent=2))
