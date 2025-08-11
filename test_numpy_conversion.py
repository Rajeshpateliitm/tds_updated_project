"""
Test script to verify NumPy type conversion works correctly
"""

import numpy as np
from web_scraping_module import WebScrapingModule

def test_numpy_conversion():
    """Test that NumPy types are properly converted to Python types"""
    scraper = WebScrapingModule()
    
    # Test different NumPy types
    test_values = [
        np.int32(42),
        np.int64(123),
        np.float32(3.14159),
        np.float64(0.485782),
        np.array([1, 2, 3]),
        "regular string",
        42,  # regular Python int
        3.14,  # regular Python float
    ]
    
    print("🧪 Testing NumPy Type Conversion:")
    print("=" * 50)
    
    for i, value in enumerate(test_values):
        original_type = type(value)
        converted = scraper._convert_to_python_types(value)
        converted_type = type(converted)
        
        print(f"Test {i+1}:")
        print(f"  Original: {value} ({original_type})")
        print(f"  Converted: {converted} ({converted_type})")
        
        # Verify conversion
        if isinstance(value, np.integer):
            assert isinstance(converted, int), f"Expected int, got {type(converted)}"
            print("  ✅ NumPy integer → Python int")
        elif isinstance(value, np.floating):
            assert isinstance(converted, float), f"Expected float, got {type(converted)}"
            print("  ✅ NumPy float → Python float")
        elif isinstance(value, np.ndarray):
            assert isinstance(converted, list), f"Expected list, got {type(converted)}"
            print("  ✅ NumPy array → Python list")
        else:
            assert converted == value, f"Non-NumPy value should remain unchanged"
            print("  ✅ Non-NumPy value unchanged")
        print()
    
    print("🎉 All NumPy type conversions working correctly!")
    
    # Test the specific case mentioned by user
    print("\n🎯 Testing Specific Correlation Case:")
    print("=" * 50)
    
    # Simulate the correlation calculation that was returning np.float64
    import pandas as pd
    
    # Create sample data
    data = {
        'Rank': [1, 2, 3, 4, 5],
        'Peak': [1, 1, 2, 3, 4]
    }
    df = pd.DataFrame(data)
    
    # Calculate correlation (this would normally return np.float64)
    raw_correlation = df['Rank'].corr(df['Peak'])
    print(f"Raw correlation: {raw_correlation} ({type(raw_correlation)})")
    
    # Test our conversion
    converted_correlation = scraper._convert_to_python_types(raw_correlation)
    print(f"Converted correlation: {converted_correlation} ({type(converted_correlation)})")
    
    # Verify it's now a Python float
    assert isinstance(converted_correlation, float), f"Expected Python float, got {type(converted_correlation)}"
    print("✅ Correlation now returns pure Python float!")
    
    # Test expected response format
    print(f"\n📄 Expected Response Format:")
    sample_response = [
        1,  # Python int
        'Titanic',  # Python string
        converted_correlation,  # Python float (not np.float64)
        'data:image/png;base64,iVBORw0KGgoAAAANSUhE'  # Python string
    ]
    
    print(f"Sample response: {sample_response}")
    for i, item in enumerate(sample_response):
        print(f"  Item {i}: {item} ({type(item)})")
    
    print("\n🚀 All data types are now pure Python types!")

if __name__ == "__main__":
    test_numpy_conversion()
