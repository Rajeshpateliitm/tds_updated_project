# **FINAL COMPREHENSIVE PLAN: Data Analyst Agent with Gemini Flash**

## **🎯 OVERVIEW**

A comprehensive Data Analyst Agent that can handle ANY data analysis task within 3 minutes, supporting:

- **Web Scraping** (Wikipedia, general websites)
- **Database Queries** (S3 Parquet, DuckDB, cloud databases)
- **CSV File Analysis** (Business domains: Sales, Finance, HR, Marketing, etc.)
- **Multi-format Data** (JSON, PDF, Images, Excel)
- **Advanced Visualizations** (Base64 encoded, < 100KB)
- **AI-Powered Insights** (Gemini Flash integration)

---

## **🏗️ SYSTEM ARCHITECTURE**

### **Core Components:**

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   API Gateway   │    │  File Processor  │    │ LLM Integration │
│   (FastAPI)     │◄──►│   (Multi-format) │◄──►│ (Gemini Flash)  │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ Data Extraction │    │  Analysis Engine │    │  Visualization  │
│   & Scraping    │◄──►│  (Statistical)   │◄──►│     Engine      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ Database Engine │    │ Response Builder │    │  Security &     │
│ (DuckDB/S3)     │◄──►│   (JSON/Array)   │◄──►│   Validation    │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

---

## **📊 ALL SUPPORTED SCENARIOS**

### **SCENARIO 1: WEB SCRAPING ANALYSIS**

**Input:** `questions.txt` + Optional: `image.png`, `data.csv`
**Example:** Wikipedia highest-grossing films analysis

**Sample Request:**

```bash
curl "https://app.example.com/api/" \
  -F "questions.txt=@wikipedia_movies.txt" \
  -F "reference.png=@movie_chart.png"
```

**Sample Questions:**

```txt
Scrape the list of highest grossing films from Wikipedia:
https://en.wikipedia.org/wiki/List_of_highest-grossing_films

1. How many $2 bn movies were released before 2000?
2. Which is the earliest film that grossed over $1.5 bn?
3. What's the correlation between Rank and Peak?
4. Draw a scatterplot of Rank vs Peak with dotted red regression line.
```

**Required Functions:**

- `scrape_wikipedia_tables(url, table_selector)`
- `extract_movie_data(scraped_html)`
- `filter_movies_by_revenue(df, threshold, year_filter)`
- `calculate_rank_peak_correlation(df)`
- `create_regression_scatterplot(df, x_col, y_col, style="dotted_red")`

---

### **SCENARIO 2: DATABASE QUERY ANALYSIS**

**Input:** `questions.txt` with database connection details

**Sample Questions:**

```txt
Indian High Court Dataset Analysis:
Connect to s3://indian-high-court-judgments/metadata/parquet/

1. Which high court disposed the most cases from 2019-2022?
2. What's the regression slope of date_of_registration - decision_date by year for court=33_10?
3. Plot year vs days of delay as scatterplot with regression line (base64 encoded).
```

**Required Functions:**

- `connect_to_s3_bucket(bucket_url, region)`
- `query_parquet_data(sql_query, partitions)`
- `aggregate_cases_by_court(df, year_range, group_col)`
- `calculate_case_delays(df, reg_date_col, decision_date_col)`
- `perform_temporal_regression(df, x_col, y_col, group_col)`

---

### **SCENARIO 3: CSV + QUESTIONS ANALYSIS**

#### **A. SALES DATA ANALYSIS**

**Input:** `questions.txt` + `sales_data.csv`

**Sample CSV:**

```csv
date,product,category,sales_amount,quantity,region,salesperson
2024-01-15,Laptop,Electronics,1200.50,1,North,John Smith
2024-01-16,Mouse,Electronics,25.99,2,South,Sarah Johnson
2024-01-17,Desk,Furniture,450.00,1,East,Mike Wilson
```

**Sample Questions:**

```txt
Analyze sales data and return JSON array:
1. Total sales by region for Q1 2024
2. Product category with highest average sale amount
3. Correlation between quantity and sales_amount
4. Top 10 products by revenue bar chart (base64)
5. Month-over-month growth rate
```

**Required Functions:**

- `analyze_sales_by_region(df, quarter, year)`
- `calculate_category_performance(df, group_col, metric_col)`
- `create_revenue_visualization(df, chart_type, top_n)`
- `calculate_growth_metrics(df, date_col, metric_col, period)`

#### **B. FINANCIAL PERFORMANCE ANALYSIS**

**Input:** `questions.txt` + `stock_data.csv`

**Sample CSV:**

```csv
date,company,stock_price,volume,market_cap,sector,revenue_millions
2024-01-01,AAPL,180.25,45000000,2800000,Technology,365000
2024-01-01,MSFT,420.15,25000000,3100000,Technology,275000
```

**Sample Questions:**

```txt
Financial analysis - return JSON object:
{
  "pe_ratio_trend_technology": "...",
  "highest_revenue_per_market_cap": "...",
  "sector_performance_chart": "data:image/png;base64,..."
}
```

**Required Functions:**

- `calculate_financial_ratios(df, price_col, revenue_col, market_cap_col)`
- `analyze_sector_performance(df, sector_col, metrics)`
- `create_financial_dashboards(df, chart_configs)`

#### **C. CUSTOMER ANALYTICS**

**Input:** `questions.txt` + `customer_data.csv`

**Sample CSV:**

```csv
customer_id,age,gender,signup_date,subscription_type,monthly_spend,churn_status
C001,25,M,2023-06-15,Premium,89.99,0
C002,34,F,2023-07-22,Basic,29.99,1
```

**Required Functions:**

- `analyze_customer_demographics(df, segment_cols, metric_cols)`
- `calculate_churn_analysis(df, group_col, churn_col)`
- `compute_customer_lifetime_value(df, spend_col, tenure_col)`
- `predict_customer_behavior(df, features, target)`

#### **D. HR & EMPLOYEE ANALYSIS**

**Input:** `questions.txt` + `employee_data.csv`

**Sample CSV:**

```csv
employee_id,department,position,salary,performance_rating,training_hours
E001,IT,Developer,75000,4.2,40
E002,Marketing,Manager,85000,4.7,55
```

**Required Functions:**

- `analyze_compensation_structure(df, dept_col, salary_col)`
- `correlate_performance_metrics(df, perf_col, training_col)`
- `calculate_retention_rates(df, hire_date_col, status_col)`

#### **E. MARKETING CAMPAIGN ANALYSIS**

**Input:** `questions.txt` + `campaign_data.csv`

**Sample CSV:**

```csv
campaign_id,channel,budget,impressions,clicks,conversions,revenue
C001,Facebook,5000,150000,7500,450,22500
C002,Google,8000,200000,12000,800,40000
```

**Required Functions:**

- `calculate_marketing_roi(df, budget_col, revenue_col)`
- `analyze_conversion_funnel(df, impression_col, click_col, conversion_col)`
- `optimize_budget_allocation(df, performance_metrics)`

#### **F. INVENTORY MANAGEMENT**

**Input:** `questions.txt` + `inventory_data.csv`

**Sample CSV:**

```csv
product_id,current_stock,reorder_level,unit_cost,last_order_date,supplier
P001,150,50,12.50,2024-07-15,Supplier1
P002,25,100,45.00,2024-06-20,Supplier2
```

**Required Functions:**

- `identify_reorder_candidates(df, stock_col, reorder_col)`
- `calculate_inventory_valuation(df, stock_col, cost_col)`
- `predict_stockout_dates(df, consumption_rate, current_stock)`

---

### **SCENARIO 4: MULTI-FORMAT DATA ANALYSIS**

**Input:** `questions.txt` + `data.json` + `report.pdf` + `chart.png`

**Sample Questions:**

```txt
Analyze multi-format dataset:
1. Extract numerical data from PDF tables
2. Combine with JSON metadata
3. Use image for reference/validation
4. Generate comprehensive analysis report
5. Create integrated dashboard visualization
```

**Required Functions:**

- `extract_pdf_tables(pdf_file, table_patterns)`
- `parse_json_structures(json_file, schema_detection)`
- `perform_ocr_analysis(image_file, text_extraction)`
- `integrate_multi_source_data(pdf_data, json_data, image_data)`

---

## **🔧 CORE SYSTEM MODULES**

### **1. INPUT PROCESSING MODULE**

```python
class InputProcessor:
    def parse_multipart_request(self, request)
    def detect_file_formats(self, files)
    def extract_questions(self, questions_file)
    def validate_inputs(self, files, questions)
    def sanitize_data(self, raw_data)
```

### **2. WEB SCRAPING MODULE**

```python
class WebScrapingEngine:
    def scrape_wikipedia_tables(self, url, selectors)
    def scrape_dynamic_content(self, url, js_rendering=True)
    def extract_structured_data(self, html, data_patterns)
    def handle_rate_limiting(self, requests_per_second=1)
    def validate_scraped_data(self, data, expected_schema)
```

### **3. DATABASE QUERY MODULE**

```python
class DatabaseEngine:
    def connect_to_s3(self, bucket_url, credentials)
    def execute_duckdb_queries(self, sql, parameters)
    def query_parquet_partitions(self, path_pattern, filters)
    def optimize_large_queries(self, query, data_size)
    def handle_query_timeouts(self, query, max_time=120)
```

### **4. CSV ANALYSIS MODULE**

```python
class CSVAnalyzer:
    def auto_detect_analysis_type(self, df, questions)
    def perform_domain_specific_analysis(self, df, domain)
    def calculate_statistical_metrics(self, df, metrics_list)
    def generate_insights_with_ai(self, df, analysis_results)
    def validate_analysis_completeness(self, results, questions)
```

### **5. VISUALIZATION MODULE**

```python
class VisualizationEngine:
    def create_statistical_plots(self, data, plot_type, styling)
    def generate_business_dashboards(self, metrics, layout)
    def optimize_image_size(self, plot, max_size_kb=100)
    def convert_to_base64(self, image, format="PNG")
    def apply_professional_styling(self, plot, theme="business")
```

### **6. LLM INTEGRATION MODULE**

```python
class GeminiFlashIntegration:
    def analyze_question_intent(self, questions_text)
    def generate_analysis_insights(self, data_summary, results)
    def suggest_additional_analysis(self, current_results)
    def validate_results_accuracy(self, calculations, context)
    def explain_complex_findings(self, statistical_results)
```

### **7. RESPONSE BUILDER MODULE**

```python
class ResponseBuilder:
    def format_json_array_response(self, results_list)
    def format_json_object_response(self, results_dict)
    def embed_visualizations(self, charts, response_structure)
    def validate_response_format(self, response, requirements)
    def compress_large_responses(self, response, max_size)
```

---

## **📈 ADVANCED ANALYSIS CAPABILITIES**

### **Statistical Analysis Functions:**

- `calculate_correlations(df, method="pearson")`
- `perform_regression_analysis(df, x_cols, y_col, model_type)`
- `detect_outliers(df, columns, method="iqr")`
- `calculate_distributions(df, columns, distribution_types)`
- `perform_hypothesis_tests(df, test_type, significance_level)`
- `analyze_time_series(df, date_col, value_col, frequency)`

### **Business Intelligence Functions:**

- `calculate_kpis(df, kpi_definitions, time_period)`
- `perform_cohort_analysis(df, customer_col, date_col, value_col)`
- `analyze_seasonal_patterns(df, date_col, value_col, season_type)`
- `calculate_customer_segments(df, segmentation_criteria)`
- `perform_abc_analysis(df, value_col, category_col)`
- `forecast_trends(df, date_col, value_col, periods_ahead)`

### **Data Quality Functions:**

- `assess_data_quality(df, quality_metrics)`
- `detect_data_anomalies(df, anomaly_types)`
- `suggest_data_cleaning(df, issues_detected)`
- `validate_data_consistency(df, business_rules)`
- `identify_missing_patterns(df, missing_threshold)`

---

## **🎨 VISUALIZATION LIBRARY**

### **Chart Types Supported:**

- **Statistical:** Scatter plots, histograms, box plots, violin plots
- **Business:** Bar charts, line charts, pie charts, waterfall charts
- **Advanced:** Heatmaps, treemaps, sunburst charts, radar charts
- **Time Series:** Candlestick, area charts, seasonal decomposition
- **Relationship:** Network graphs, correlation matrices, bubble charts

### **Styling Options:**

- **Professional Themes:** Business, academic, minimal, dark mode
- **Color Palettes:** Colorblind-friendly, brand colors, gradient schemes
- **Annotations:** Trend lines, confidence intervals, statistical markers
- **Interactive Elements:** Hover details, zoom capabilities, legends

---

## **⚡ PERFORMANCE OPTIMIZATION**

### **Speed Optimizations:**

- **Parallel Processing:** Multi-threaded data processing
- **Memory Management:** Chunked processing for large datasets
- **Caching:** Redis for repeated queries and computations
- **Query Optimization:** Smart SQL query planning
- **Lazy Loading:** Load data only when needed

### **Response Time Targets:**

- **Simple CSV Analysis:** < 30 seconds
- **Web Scraping:** < 60 seconds
- **Database Queries:** < 90 seconds
- **Complex Multi-source:** < 180 seconds (3 minutes max)

---

## **🛡️ SECURITY & COMPLIANCE**

### **Security Measures:**

```python
class SecurityLayer:
    def sanitize_file_uploads(self, files)
    def validate_sql_queries(self, query, whitelist)
    def implement_rate_limiting(self, requests_per_minute=60)
    def encrypt_sensitive_data(self, data, encryption_key)
    def audit_data_access(self, user_id, data_accessed, timestamp)
    def validate_urls(self, urls, allowed_domains)
```

### **Data Privacy:**

- **Data Anonymization:** Remove PII automatically
- **Secure Storage:** Temporary data encryption
- **Access Logging:** Track all data interactions
- **Retention Policies:** Auto-delete after processing

---

## **🚀 DEPLOYMENT ARCHITECTURE**

### **Technology Stack:**

- **API Framework:** FastAPI with auto-documentation
- **LLM Integration:** Google Gemini Flash API
- **Data Processing:** Pandas, NumPy, DuckDB
- **Visualization:** Matplotlib, Seaborn, Plotly
- **Web Scraping:** BeautifulSoup, Scrapy, Playwright
- **Database:** PostgreSQL, Redis (caching)
- **Containerization:** Docker with multi-stage builds
- **Orchestration:** Kubernetes with auto-scaling

### **Infrastructure Requirements:**

- **CPU:** 8+ cores for parallel processing
- **Memory:** 32GB+ RAM for large dataset handling
- **Storage:** SSD for fast I/O operations
- **Network:** High-bandwidth for web scraping and API calls

---

## **📝 API ENDPOINT SPECIFICATION**

### **Request Format:**

```bash
POST https://app.example.com/api/
Content-Type: multipart/form-data

# Required:
questions.txt (always present)

# Optional (based on scenario):
data.csv
financial_data.json
report.pdf
reference_image.png
config.yaml
```

### **Response Formats:**

#### **JSON Array Response:**

```json
[1, "Titanic", 0.485782, "data:image/png;base64,iVBORw0KG..."]
```

#### **JSON Object Response:**

```json
{
  "total_sales_by_region": { "North": 125000, "South": 98000 },
  "highest_performing_category": "Electronics",
  "correlation_coefficient": 0.742,
  "revenue_chart": "data:image/png;base64,iVBORw0KG...",
  "growth_rate": "12.5%"
}
```

---

## **🧪 TESTING & VALIDATION**

### **Test Scenarios:**

1. **Wikipedia Movies Analysis** - Verify scraping accuracy
2. **Indian Court Database** - Test large-scale data processing
3. **CSV Business Analytics** - Validate domain-specific analysis
4. **Multi-format Integration** - Test file format handling
5. **Error Handling** - Network failures, malformed data
6. **Performance Testing** - Response time under load

### **Validation Framework:**

```python
class ValidationSuite:
    def validate_numerical_accuracy(self, calculated, expected, tolerance)
    def validate_visualization_requirements(self, image, specifications)
    def validate_response_format(self, response, expected_structure)
    def validate_processing_time(self, start_time, max_duration)
    def validate_data_integrity(self, original, processed)
```

---

## **📋 IMPLEMENTATION ROADMAP**

### **Phase 1: Core Infrastructure (Week 1-2)**

- Set up FastAPI application structure
- Implement file upload and parsing
- Integrate Gemini Flash API
- Basic response formatting

### **Phase 2: Web Scraping (Week 3)**

- Wikipedia scraping module
- General website scraping
- Data extraction and cleaning
- Error handling and retries

### **Phase 3: Database Integration (Week 4)**

- DuckDB integration
- S3 parquet file access
- Query optimization
- Large dataset handling

### **Phase 4: CSV Analysis (Week 5-6)**

- Domain-specific analysis modules
- Statistical computing functions
- Business intelligence calculations
- Automated insight generation

### **Phase 5: Visualization (Week 7)**

- Chart generation library
- Base64 encoding optimization
- Professional styling themes
- Size optimization algorithms

### **Phase 6: Integration & Testing (Week 8)**

- End-to-end testing
- Performance optimization
- Security hardening
- Documentation completion

---

## **🎯 SUCCESS METRICS**

### **Performance KPIs:**

- ✅ **Response Time:** < 3 minutes for all scenarios
- ✅ **Accuracy:** 95%+ correct analysis results
- ✅ **Coverage:** Handle 100+ different question types
- ✅ **Reliability:** 99.9% uptime
- ✅ **Scalability:** 1000+ concurrent requests

### **Quality Metrics:**

- ✅ **Data Quality:** Automated validation and cleaning
- ✅ **Visualization Quality:** Professional, publication-ready charts
- ✅ **Insight Quality:** AI-powered, actionable recommendations
- ✅ **User Experience:** Intuitive API, comprehensive error messages

---

This comprehensive plan covers all scenarios from web scraping to complex database queries to business CSV analysis, with a complete technical architecture ready for implementation with Gemini Flash as the AI engine.
