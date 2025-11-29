import requests
import json

BASE = 'http://localhost:8000'
API = BASE + '/api/tasks/analyze/'

headers = {
    'Content-Type': 'application/json'
}

# Preflight-like OPTIONS request
try:
    opt = requests.options(API, headers=headers, timeout=5)
    print('OPTIONS status:', opt.status_code)
    for k,v in opt.headers.items():
        if 'access-control' in k.lower() or 'allow' in k.lower():
            print(k+':', v)
except Exception as e:
    print('OPTIONS error:', e)

# POST test (no auth)
payload = {
    'strategy': 'smart-balance',
    'tasks': [
        {'title': 'CORS test', 'description': '', 'due_date': None, 'estimated_hours': 1, 'importance': 5, 'priority': 'medium'}
    ]
}

try:
    resp = requests.post(API, headers=headers, data=json.dumps(payload), timeout=5)
    print('\nPOST status:', resp.status_code)
    print('Response headers:')
    for k,v in resp.headers.items():
        if 'access-control' in k.lower() or 'allow' in k.lower():
            print(k+':', v)
    print('Body:', resp.text[:1000])
except Exception as e:
    print('\nPOST error:', e)
