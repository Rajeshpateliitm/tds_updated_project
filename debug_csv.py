import pandas as pd
from csv_analysis_module import CSVAnalysisModule

# Test the CSV module directly
df = pd.read_csv('sample-sales.csv')
print("DataFrame:")
print(df.head())
print()

csv_module = CSVAnalysisModule()

# Test structured request
questions_text = """Analyze `sample-sales.csv`.

Return a JSON object with keys:
- `total_sales`: number
- `top_region`: string
- `day_sales_correlation`: number
- `bar_chart`: base64 PNG string under 100kB
- `median_sales`: number
- `total_sales_tax`: number
- `cumulative_sales_chart`: base64 PNG string under 100kB

Answer:
1. What is the total sales across all regions?
2. Which region has the highest total sales?
3. What is the correlation between day of month and sales? (Use the date column.)
4. Plot total sales by region as a bar chart with blue bars. Encode as base64 PNG.
5. What is the median sales amount across all orders?
6. What is the total sales tax if the tax rate is 10%?
7. Plot cumulative sales over time as a line chart with a red line. Encode as base64 PNG."""

print("Testing CSV module directly:")
result = csv_module.process_csv_analysis(df, [questions_text])
print(f"Result type: {type(result)}")
print(f"Result: {result}")
if isinstance(result, dict):
    print(f"Keys: {list(result.keys())}")
    for key, value in result.items():
        print(f"  {key}: {type(value)} = {str(value)[:100]}...")
