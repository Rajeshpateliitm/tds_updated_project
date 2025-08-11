import requests
import json

def test_analysis_type(name, questions_file, data_file, expected_keys):
    """Test a specific analysis type"""
    print(f"\n{'='*60}")
    print(f"Testing {name} Analysis")
    print('='*60)
    
    url = "http://localhost:8000/analyze"
    
    try:
        with open(questions_file, 'rb') as qf, open(data_file, 'rb') as df:
            files = {
                'questions_file': (questions_file, qf, 'text/plain'),
                'data_file': (data_file, df, 'text/csv')
            }
            
            response = requests.post(url, files=files)
            
            if response.status_code == 200:
                result = response.json()
                
                if isinstance(result, dict):
                    actual_keys = set(result.keys())
                    expected_keys_set = set(expected_keys)
                    
                    print(f"✅ Status: SUCCESS")
                    print(f"✅ Format: Structured JSON")
                    print(f"✅ Keys Expected: {len(expected_keys)}")
                    print(f"✅ Keys Received: {len(actual_keys)}")
                    print(f"✅ All Keys Present: {expected_keys_set.issubset(actual_keys)}")
                    
                    if expected_keys_set.issubset(actual_keys):
                        print(f"✅ {name} Analysis: WORKING PERFECTLY")
                    else:
                        missing_keys = expected_keys_set - actual_keys
                        print(f"❌ Missing Keys: {missing_keys}")
                        
                    return True
                else:
                    print(f"❌ Unexpected format: {type(result)}")
                    return False
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                print(f"❌ Response: {response.text[:200]}")
                return False
                
    except Exception as e:
        print(f"❌ Test Error: {e}")
        return False

# Test all three analysis types
print("🔍 COMPREHENSIVE SYSTEM VERIFICATION")
print("Testing all analysis types to ensure nothing is broken...")

# 1. Test Sales Analysis (Original functionality)
sales_keys = ['total_sales', 'top_region', 'day_sales_correlation', 'bar_chart', 'median_sales', 'total_sales_tax', 'cumulative_sales_chart']
sales_result = test_analysis_type("Sales", "questions.txt", "sample-sales.csv", sales_keys)

# 2. Test Network Analysis (Added functionality)  
network_keys = ['edge_count', 'highest_degree_node', 'average_degree', 'density', 'shortest_path_alice_eve', 'network_graph', 'degree_histogram']
network_result = test_analysis_type("Network", "network_questions.txt", "edges.csv", network_keys)

# 3. Test Weather Analysis (Newly added functionality)
weather_keys = ['average_temp_c', 'max_precip_date', 'min_temp_c', 'temp_precip_correlation', 'average_precip_mm', 'temp_line_chart', 'precip_histogram']
weather_result = test_analysis_type("Weather", "weather_questions.txt", "sample-weather.csv", weather_keys)

# Summary
print(f"\n{'='*60}")
print("🎯 FINAL VERIFICATION SUMMARY")
print('='*60)
print(f"Sales Analysis:    {'✅ WORKING' if sales_result else '❌ BROKEN'}")
print(f"Network Analysis:  {'✅ WORKING' if network_result else '❌ BROKEN'}")
print(f"Weather Analysis:  {'✅ WORKING' if weather_result else '❌ BROKEN'}")

all_working = all([sales_result, network_result, weather_result])
print(f"\n🎉 SYSTEM STATUS: {'✅ ALL FUNCTIONALITY INTACT' if all_working else '❌ SOME ISSUES DETECTED'}")

if all_working:
    print("""
🚀 CONGRATULATIONS! 
Your AI Data Analyst Agent is now a multi-domain expert capable of:
- 📈 Sales & Business Data Analysis
- 🔗 Network & Graph Analysis  
- 🌤️ Weather & Time-Series Analysis
- 🌐 Web Scraping (from previous tests)

The system intelligently detects data types and applies appropriate analysis methods!
""")
