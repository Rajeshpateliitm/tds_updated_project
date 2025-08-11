import requests
import json

# Test the network analysis
url = "http://localhost:8000/analyze"

# Network analysis questions
network_questions = """Use the undirected network in `edges.csv`.

Return a JSON object with keys:
- `edge_count`: number
- `highest_degree_node`: string
- `average_degree`: number
- `density`: number
- `shortest_path_alice_eve`: number
- `network_graph`: base64 PNG string under 100kB
- `degree_histogram`: base64 PNG string under 100kB

Answer:
1. How many edges are in the network?
2. Which node has the highest degree?
3. What is the average degree of the network?
4. What is the network density?
5. What is the length of the shortest path between Alice and Eve?
6. Draw the network with nodes labelled and edges shown. Encode as base64 PNG.
7. Plot the degree distribution as a bar chart with green bars. Encode as base64 PNG."""

print("Network Analysis Questions:")
print(network_questions)
print("\n" + "="*50 + "\n")

try:
    # Create a temporary questions file
    with open('network_questions.txt', 'w') as f:
        f.write(network_questions)
    
    # Test with questions file and network data
    with open('network_questions.txt', 'rb') as questions_file, open('edges.csv', 'rb') as data_file:
        files = {
            'questions_file': ('network_questions.txt', questions_file, 'text/plain'),
            'data_file': ('edges.csv', data_file, 'text/csv')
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
                print("\nNetwork Analysis Results:")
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
