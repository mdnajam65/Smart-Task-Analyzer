import requests
import json
import os

url = 'http://127.0.0.1:8000/api/tasks/analyze/'
payload = {
    'tasks': [
        {
            'title': 'Fix critical bug',
            'due_date': '2025-11-30T18:00:00Z',
            'estimated_hours': 2,
            'importance': 8,
            'description': 'High priority issue'
        },
        {
            'title': 'Update documentation',
            'due_date': '2025-12-05T17:00:00Z',
            'estimated_hours': 4,
            'importance': 5,
            'description': 'Docs need refresh'
        }
    ],
    'strategy': 'smart-balance'
}

def main():
    token = os.environ.get('API_TOKEN')
    headers = {}
    if token:
        headers['Authorization'] = f'Token {token}'

    try:
        resp = requests.post(url, json=payload, headers=headers if headers else None)
        print(f'Status Code: {resp.status_code}')
        try:
            print(f'Response:\n{json.dumps(resp.json(), indent=2)}')
        except Exception:
            print('Response text:', resp.text)
    except Exception as e:
        print(f'Error: {e}')

if __name__ == '__main__':
    main()
