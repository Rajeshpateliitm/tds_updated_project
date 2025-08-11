#!/usr/bin/env python3
"""
Simple test script for the Data Analyst Agent API
"""
import requests
import json

def test_api():
    # Test with the question.txt file
    url = "http://localhost:8000/api"
    
    # Read the questions file
    with open("question.txt", "r", encoding="utf-8") as f:
        questions_content = f.read()
    
    # Send request
    files = {
        'questions_file': ('question.txt', questions_content, 'text/plain')
    }
    data = {
        'include_metadata': True
    }
    
    try:
        response = requests.post(url, files=files, data=data)
        
        if response.status_code == 200:
            result = response.json()
            print("✅ API Request Successful!")
            print(f"📊 Got {len(result.get('answers', []))} answers:")
            
            for i, answer in enumerate(result.get('answers', []), 1):
                if isinstance(answer, str) and answer.startswith('data:image'):
                    print(f"  {i}. [Base64 encoded image - {len(answer)} chars]")
                else:
                    print(f"  {i}. {answer}")
            
            if 'metadata' in result:
                print(f"\n📈 Metadata:")
                print(f"  - Modules used: {result['metadata'].get('modules_used', [])}")
                print(f"  - Processing time: {result['metadata'].get('processing_time_seconds', 0):.2f}s")
        else:
            print(f"❌ API Error {response.status_code}:")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("❌ Could not connect to API. Make sure the server is running on localhost:8000")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("🤖 Testing Data Analyst Agent API")
    print("=" * 40)
    test_api()
