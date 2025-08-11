import requests
import json

def test_response_format():
    """Test that the API returns the expected format"""
    
    # Test URL
    url = "http://localhost:8000/analyze"
    
    # Test data
    test_question = "What movie won the Academy Award for Best Picture in 1998?"
    
    # Make request
    data = {"questions": test_question}
    
    try:
        response = requests.post(url, data=data)
        print(f"Status code: {response.status_code}")
        print(f"Response headers: {response.headers}")
        print(f"Raw response: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Response type: {type(result)}")
            print(f"Response content: {result}")
            
            # Check if it's a list (expected format)
            if isinstance(result, list):
                print("✓ SUCCESS: Response is in expected list format")
                print(f"Answer: {result}")
            else:
                print("✗ ISSUE: Response is not in expected list format")
                print(f"Actual format: {result}")
                
        else:
            print(f"Error: {response.status_code} - {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("Error: Could not connect to the server. Make sure it's running on localhost:8000")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_response_format()
