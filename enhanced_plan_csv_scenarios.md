# **ENHANCED PLAN: CSV-Based Analysis Scenarios**

## **CSV + Questions.txt Scenarios**

### **A. SALES DATA ANALYSIS**

**Sample CSV Structure:**

```csv
date,product,category,sales_amount,quantity,region,salesperson
2024-01-15,Laptop,Electronics,1200.50,1,North,John
2024-01-16,Mouse,Electronics,25.99,2,South,Sarah
2024-01-17,Desk,Furniture,450.00,1,East,Mike
```

**Sample Questions:**

```txt
Analyze the sales data and answer the following:
1. What is the total sales by region for Q1 2024?
2. Which product category has the highest average sale amount?
3. Show correlation between quantity and sales_amount.
4. Create a bar chart showing top 10 products by revenue. Encode as base64 data URI.
5. What is the month-over-month growth rate?
```

**Required Functions:**

- `analyze_sales_by_region(df, quarter, year)`
- `calculate_category_averages(df, groupby_col, metric_col)`
- `create_revenue_bar_chart(df, top_n=10)`
- `calculate_mom_growth(df, date_col, metric_col)`

---

### **B. CUSTOMER DATA ANALYSIS**

**Sample CSV Structure:**

```csv
customer_id,age,gender,signup_date,subscription_type,monthly_spend,churn_status
C001,25,M,2023-06-15,Premium,89.99,0
C002,34,F,2023-07-22,Basic,29.99,1
C003,45,M,2023-08-10,Premium,89.99,0
```

**Sample Questions:**

```txt
Analyze customer behavior and respond with JSON:
{
  "average_age_by_subscription": "...",
  "churn_rate_by_gender": "...",
  "monthly_spend_correlation_with_age": "...",
  "customer_lifetime_value_plot": "data:image/png;base64,..."
}
```

**Required Functions:**

- `analyze_demographics(df, group_cols, metric_cols)`
- `calculate_churn_rates(df, group_col, churn_col)`
- `compute_customer_ltv(df, spend_col, tenure_col)`
- `create_demographic_visualizations(df)`

---

### **C. FINANCIAL PERFORMANCE ANALYSIS**

**Sample CSV Structure:**

```csv
date,company,stock_price,volume,market_cap,sector,revenue_millions
2024-01-01,AAPL,180.25,45000000,2800000,Technology,365000
2024-01-01,MSFT,420.15,25000000,3100000,Technology,275000
2024-01-01,JPM,165.80,30000000,480000,Finance,125000
```

**Sample Questions:**

```txt
Perform financial analysis and return JSON array:
["What is the P/E ratio trend for Technology sector?",
 "Which company has the highest revenue per market cap ratio?",
 "Show sector performance comparison as stacked bar chart",
 "Calculate volatility index for each stock over time period"]
```

**Required Functions:**

- `calculate_financial_ratios(df, price_col, revenue_col, market_cap_col)`
- `analyze_sector_performance(df, sector_col, metrics)`
- `calculate_stock_volatility(df, price_col, group_col)`
- `create_financial_charts(df, chart_type, metrics)`

---

### **D. INVENTORY MANAGEMENT ANALYSIS**

**Sample CSV Structure:**

```csv
product_id,product_name,category,current_stock,reorder_level,unit_cost,last_order_date,supplier
P001,Widget A,Tools,150,50,12.50,2024-07-15,Supplier1
P002,Gadget B,Electronics,25,100,45.00,2024-06-20,Supplier2
P003,Part C,Components,200,75,8.25,2024-07-30,Supplier1
```

**Sample Questions:**

```txt
Analyze inventory data:
1. Which products need immediate reordering (below reorder level)?
2. What is the total inventory value by category?
3. Calculate inventory turnover ratio by supplier.
4. Generate inventory aging analysis chart (base64 encoded).
5. Predict when each product will need reordering based on historical data.
```

**Required Functions:**

- `identify_reorder_candidates(df, stock_col, reorder_col)`
- `calculate_inventory_value(df, stock_col, cost_col, group_col)`
- `compute_turnover_ratios(df, sales_data, inventory_data)`
- `predict_reorder_dates(df, consumption_rate, current_stock)`

---

### **E. HR/EMPLOYEE ANALYSIS**

**Sample CSV Structure:**

```csv
employee_id,name,department,position,hire_date,salary,performance_rating,training_hours
E001,John Smith,IT,Developer,2022-03-15,75000,4.2,40
E002,Sarah Jones,Marketing,Manager,2021-08-22,85000,4.7,55
E003,Mike Wilson,Sales,Representative,2023-01-10,55000,3.8,25
```

**Sample Questions:**

```txt
HR Analytics - Return as JSON object:
{
  "department_salary_analysis": "...",
  "performance_vs_training_correlation": "...",
  "employee_retention_by_department": "...",
  "salary_distribution_plot": "data:image/png;base64,..."
}
```

**Required Functions:**

- `analyze_compensation_by_dept(df, dept_col, salary_col)`
- `correlate_performance_training(df, perf_col, training_col)`
- `calculate_retention_metrics(df, hire_date_col, dept_col)`
- `create_hr_visualizations(df, chart_type, metrics)`

---

### **F. MARKETING CAMPAIGN ANALYSIS**

**Sample CSV Structure:**

```csv
campaign_id,channel,start_date,end_date,budget,impressions,clicks,conversions,revenue
C001,Facebook,2024-06-01,2024-06-30,5000,150000,7500,450,22500
C002,Google,2024-06-01,2024-06-30,8000,200000,12000,800,40000
C003,Email,2024-06-01,2024-06-30,2000,50000,2500,200,10000
```

**Sample Questions:**

```txt
Marketing Performance Analysis:
1. Calculate ROI and ROAS for each campaign channel.
2. What is the cost per acquisition (CPA) by channel?
3. Which channel has the best conversion rate?
4. Create a funnel analysis visualization showing impressions → clicks → conversions.
5. Recommend budget allocation for next quarter based on performance.
```

**Required Functions:**

- `calculate_marketing_metrics(df, budget_col, revenue_col, conversions_col)`
- `analyze_funnel_performance(df, impression_col, click_col, conversion_col)`
- `optimize_budget_allocation(df, performance_metrics)`
- `create_marketing_dashboards(df, metrics_list)`

---

## **ENHANCED CSV PROCESSING MODULE**

### **Core CSV Analysis Functions:**

```python
def analyze_csv_automatically(df, questions_list):
    """Auto-detect analysis type and apply appropriate methods"""

def detect_csv_patterns(df):
    """Identify data patterns: time-series, categorical, numerical"""

def generate_data_profile(df):
    """Create comprehensive data summary and quality report"""

def suggest_analysis_approaches(df, questions):
    """Recommend analysis methods based on data structure and questions"""

def perform_statistical_analysis(df, columns, analysis_type):
    """Execute various statistical tests and calculations"""

def create_interactive_visualizations(df, chart_configs):
    """Generate multiple chart types with consistent styling"""
```

### **Question Parsing Functions:**

```python
def parse_question_intent(question_text):
    """Use Gemini Flash to understand question intent and required analysis"""

def extract_metrics_from_questions(questions_list):
    """Identify specific metrics, columns, and calculations needed"""

def map_questions_to_functions(questions, df_structure):
    """Match questions to appropriate analysis functions"""

def validate_data_requirements(questions, df_columns):
    """Check if CSV has required columns for analysis"""
```

### **Response Formatting Functions:**

```python
def format_numerical_results(results_dict, precision=2):
    """Format numbers with appropriate precision and units"""

def create_structured_json_response(results, format_type):
    """Structure results according to question format (array vs object)"""

def embed_visualizations_in_response(charts_dict, response_structure):
    """Integrate base64 encoded charts into JSON response"""

def validate_response_completeness(response, original_questions):
    """Ensure all questions are answered in the response"""
```

---

## **COMMON CSV ANALYSIS PATTERNS**

### **1. Time Series Analysis**

- Detect date columns automatically
- Calculate trends, seasonality, growth rates
- Generate time-based visualizations
- Forecast future values

### **2. Categorical Analysis**

- Group by categories and calculate aggregations
- Compare performance across groups
- Create distribution analyses
- Generate comparative charts

### **3. Correlation Analysis**

- Identify numerical columns for correlation
- Calculate correlation matrices
- Create scatter plots with regression lines
- Detect multicollinearity

### **4. Financial Metrics**

- Calculate ratios and percentages
- Perform profitability analysis
- Generate financial dashboards
- Trend analysis over time

### **5. Performance Metrics**

- KPI calculations and tracking
- Benchmark comparisons
- Goal vs actual analysis
- Performance ranking

---

## **EXAMPLE IMPLEMENTATION WORKFLOW**

### **Step 1: File Processing**

```python
def process_csv_upload(csv_file, questions_file):
    # Load and validate CSV
    df = pd.read_csv(csv_file)
    questions = parse_questions_file(questions_file)

    # Data profiling
    profile = generate_data_profile(df)

    # Question analysis
    intent_analysis = analyze_question_intents(questions)

    return df, questions, profile, intent_analysis
```

### **Step 2: Analysis Execution**

```python
def execute_analysis(df, questions, profile):
    results = {}

    for i, question in enumerate(questions):
        # Determine analysis type
        analysis_type = detect_analysis_type(question, profile)

        # Execute appropriate analysis
        if analysis_type == "aggregation":
            result = perform_aggregation_analysis(df, question)
        elif analysis_type == "correlation":
            result = perform_correlation_analysis(df, question)
        elif analysis_type == "visualization":
            result = create_visualization(df, question)

        results[f"answer_{i+1}"] = result

    return results
```

### **Step 3: Response Generation**

```python
def generate_final_response(results, format_type):
    if format_type == "json_array":
        return [results[key] for key in sorted(results.keys())]
    elif format_type == "json_object":
        return results
    else:
        return format_custom_response(results)
```

---

This enhanced plan now includes specific CSV-based scenarios that commonly occur in data analysis projects. Each scenario has dedicated functions and methods to handle the unique requirements of that domain (sales, finance, HR, etc.). The system can automatically detect the type of analysis needed based on the CSV structure and questions asked.

Would you like me to start implementing any of these specific CSV analysis scenarios or focus on a particular domain?
