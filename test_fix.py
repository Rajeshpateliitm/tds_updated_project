import requests
import json

# Test the API with a simple question
url = "http://localhost:8000/analyze"

# Test data
data = {
    "questions": "1. What is the highest grossing movie of all time?"
}

try:
    response = requests.post(url, data=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"Type of result: {type(result)}")
        print(f"Result content: {result}")
        
        # This should now be a list directly, not wrapped in {"answers": ...}
        if isinstance(result, list):
            print("SUCCESS: Got list format as expected!")
            print(f"Answer: {result}")
        else:
            print("Still wrapped in object format")
            
except Exception as e:
    print(f"Error: {e}")
