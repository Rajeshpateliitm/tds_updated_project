import requests
import json

# Test the structured JSON format detection
url = "http://localhost:8000/analyze"

# Test with the questions.txt file
with open('questions.txt', 'r') as f:
    questions_content = f.read()

print("Questions content:")
print(questions_content)
print("\n" + "="*50 + "\n")

try:
    # Test with questions file and CSV data
    with open('questions.txt', 'rb') as questions_file, open('sample-sales.csv', 'rb') as data_file:
        files = {
            'questions_file': ('questions.txt', questions_file, 'text/plain'),
            'data_file': ('sample-sales.csv', data_file, 'text/csv')
        }
        
        response = requests.post(url, files=files)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\nType of result: {type(result)}")
            print(f"Result keys (if dict): {result.keys() if isinstance(result, dict) else 'N/A'}")
            
            # Check if we got the structured format
            if isinstance(result, dict) and 'total_sales' in result:
                print("SUCCESS: Got structured JSON format as expected!")
                print(f"All keys: {list(result.keys())}")
                print(f"Number of keys: {len(result.keys())}")
                
                # Show all key-value pairs (but truncate long base64 strings)
                print("\nComplete results:")
                for key, value in result.items():
                    if isinstance(value, str) and value.startswith('data:image/png;base64,'):
                        print(f"  {key}: [BASE64 IMAGE DATA - {len(value)} characters]")
                    else:
                        print(f"  {key}: {value}")
            else:
                print("Still getting list format or unexpected structure")
                print(f"Result: {result}")
                
except Exception as e:
    print(f"Error: {e}")
