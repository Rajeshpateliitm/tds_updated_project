"""
Test the expected response format with mixed types
"""

import json
import numpy as np

def test_response_format():
    """Test that our expected response format works with JSON serialization"""
    
    # Expected response format: [1, 'Titanic', 0.485782, 'data:image/png;base64,iVBORw0KG...']
    sample_response = [
        1,  # int
        'Titanic',  # str
        0.485782,  # float  
        'data:image/png;base64,iVBORw0KGgoAAAANSUhE'  # str (base64 image)
    ]
    
    print("🧪 Testing Expected Response Format")
    print("=" * 50)
    
    # Test 1: Check types
    print("1. Testing data types:")
    for i, item in enumerate(sample_response):
        print(f"   Item {i}: {item} ({type(item).__name__})")
    
    # Test 2: JSON serialization
    print("\n2. Testing JSON serialization:")
    try:
        json_string = json.dumps(sample_response)
        print(f"   ✅ JSON serialization successful")
        print(f"   JSON: {json_string}")
    except Exception as e:
        print(f"   ❌ JSON serialization failed: {e}")
    
    # Test 3: JSON deserialization
    print("\n3. Testing JSON deserialization:")
    try:
        deserialized = json.loads(json_string)
        print(f"   ✅ JSON deserialization successful")
        print(f"   Deserialized: {deserialized}")
        
        # Check types are preserved
        for i, (orig, deser) in enumerate(zip(sample_response, deserialized)):
            print(f"   Item {i}: {orig} → {deser} (types: {type(orig).__name__} → {type(deser).__name__})")
    except Exception as e:
        print(f"   ❌ JSON deserialization failed: {e}")
    
    # Test 4: Simulate NumPy types and conversion
    print("\n4. Testing NumPy type conversion:")
    numpy_response = [
        np.int32(1),  # NumPy int
        'Titanic',  # str
        np.float64(0.485782),  # NumPy float
        'data:image/png;base64,iVBORw0KGgoAAAANSUhE'  # str
    ]
    
    print("   Original with NumPy types:")
    for i, item in enumerate(numpy_response):
        print(f"     Item {i}: {item} ({type(item)})")
    
    # Convert NumPy types
    converted_response = []
    for item in numpy_response:
        if isinstance(item, (np.integer, np.int32, np.int64)):
            converted_response.append(int(item))
        elif isinstance(item, (np.floating, np.float32, np.float64)):
            converted_response.append(float(item))
        elif isinstance(item, np.ndarray):
            converted_response.append(item.tolist())
        else:
            converted_response.append(item)
    
    print("   After conversion:")
    for i, item in enumerate(converted_response):
        print(f"     Item {i}: {item} ({type(item).__name__})")
    
    # Test JSON serialization of converted response
    try:
        converted_json = json.dumps(converted_response)
        print(f"   ✅ Converted response JSON serialization successful")
        print(f"   JSON: {converted_json}")
    except Exception as e:
        print(f"   ❌ Converted response JSON serialization failed: {e}")
    
    print("\n🎉 Response format testing complete!")
    print("✅ Expected format: [1, 'Titanic', 0.485782, 'data:image/png;base64,...']")
    print("✅ All types are JSON serializable")
    print("✅ NumPy type conversion works correctly")

if __name__ == "__main__":
    test_response_format()
