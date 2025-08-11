import requests
import json

# Test the weather analysis
url = "http://localhost:8000/analyze"

# Weather analysis questions
weather_questions = """Analyze `sample-weather.csv`.

Return a JSON object with keys:
- `average_temp_c`: number
- `max_precip_date`: string
- `min_temp_c`: number
- `temp_precip_correlation`: number
- `average_precip_mm`: number
- `temp_line_chart`: base64 PNG string under 100kB
- `precip_histogram`: base64 PNG string under 100kB

Answer:
1. What is the average temperature in Celsius?
2. On which date was precipitation highest?
3. What is the minimum temperature recorded?
4. What is the correlation between temperature and precipitation?
5. What is the average precipitation in millimeters?
6. Plot temperature over time as a line chart with a red line. Encode as base64 PNG.
7. Plot precipitation as a histogram with orange bars. Encode as base64 PNG."""

print("Weather Analysis Questions:")
print(weather_questions)
print("\n" + "="*50 + "\n")

try:
    # Create a temporary questions file
    with open('weather_questions.txt', 'w') as f:
        f.write(weather_questions)
    
    # Test with questions file and weather data
    with open('weather_questions.txt', 'rb') as questions_file, open('sample-weather.csv', 'rb') as data_file:
        files = {
            'questions_file': ('weather_questions.txt', questions_file, 'text/plain'),
            'data_file': ('sample-weather.csv', data_file, 'text/csv')
        }
        
        response = requests.post(url, files=files)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\nType of result: {type(result)}")
            
            if isinstance(result, dict):
                print("SUCCESS: Got structured JSON format!")
                print(f"All keys: {list(result.keys())}")
                print(f"Number of keys: {len(result.keys())}")
                
                # Show all results
                print("\nWeather Analysis Results:")
                for key, value in result.items():
                    if isinstance(value, str) and value.startswith('data:image/png;base64,'):
                        print(f"  {key}: [BASE64 IMAGE - {len(value)} characters]")
                    else:
                        print(f"  {key}: {value}")
            else:
                print("Unexpected response format")
                print(f"Result: {result}")
        else:
            print(f"Error response: {response.text}")
                
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
