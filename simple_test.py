import requests
import json

url = "http://localhost:8000/analyze"

try:
    with open('questions.txt', 'rb') as questions_file, open('sample-sales.csv', 'rb') as data_file:
        files = {
            'questions_file': ('questions.txt', questions_file, 'text/plain'),
            'data_file': ('sample-sales.csv', data_file, 'text/csv')
        }
        
        response = requests.post(url, files=files)
        
        if response.status_code == 200:
            result = response.json()
            print(f"Result type: {type(result)}")
            
            if isinstance(result, dict):
                print("SUCCESS: Got dictionary format!")
                for key, value in result.items():
                    if isinstance(value, str) and len(value) > 100:
                        print(f"{key}: {type(value)} (length: {len(value)})")
                    else:
                        print(f"{key}: {value}")
            else:
                print(f"Still getting wrong format: {result}")
        else:
            print(f"Error {response.status_code}: {response.text}")
            
except Exception as e:
    print(f"Error: {e}")
