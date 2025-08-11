"""
Test script to verify the API response format
"""
import requests
import json

def test_api_response_format():
    """Test that API returns the expected format"""
    
    url = "http://localhost:8000/analyze"
    
    # Test data
    test_question = "What is the survival rate of passengers on the Titanic?"
    
    # Make the request
    response = requests.post(
        url,
        data={
            "questions": test_question,
            "include_metadata": False  # This should return raw list format
        }
    )
    
    print("Status code:", response.status_code)
    print("Response text:", response.text)
    
    if response.status_code == 200:
        result = response.json()
        print("Result type:", type(result))
        print("Result content:", result)
        
        # Check if it's the expected format
        if isinstance(result, list) and len(result) >= 1:
            first_item = result[0]
            print("First item:", first_item)
            print("First item type:", type(first_item))
            
            # Expected format: [1, 'Titanic', 0.485782, 'data:image/png;base64,...']
            if isinstance(first_item, list) and len(first_item) >= 4:
                print("✅ SUCCESS: Got expected list format!")
                print(f"Answer elements: {[type(x).__name__ for x in first_item]}")
                return True
            else:
                print("❌ FAIL: First item is not in expected list format")
                return False
        else:
            print("❌ FAIL: Result is not a list or is empty")
            return False
    else:
        print("❌ FAIL: API request failed")
        return False

if __name__ == "__main__":
    test_api_response_format()
