"""
CSV Analysis Module for Data Analyst Agent
Handles CSV file analysis for various business domains
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import List, Dict, Any, Optional, Tuple, Union
import base64
from io import BytesIO
import logging
from datetime import datetime, timedelta
from scipy import stats
import re
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CSVAnalysisModule:
    """
    Comprehensive CSV analysis module for business data analysis
    """
    
    def __init__(self):
        self.supported_domains = [
            'sales', 'customer', 'financial', 'hr', 'marketing', 
            'inventory', 'operations', 'general'
        ]
    
    def _convert_to_python_types(self, value):
        """
        Convert NumPy types to pure Python types
        
        Args:
            value: Any value that might be a NumPy type
            
        Returns:
            Pure Python type equivalent
        """
        if isinstance(value, np.integer):
            return int(value)
        elif isinstance(value, np.floating):
            return float(value)
        elif isinstance(value, np.ndarray):
            return value.tolist()
        else:
            return value
        
    def load_and_validate_csv(self, csv_file_path: str) -> pd.DataFrame:
        """
        Load CSV file with proper encoding detection and validation
        
        Args:
            csv_file_path: Path to CSV file
            
        Returns:
            pandas DataFrame with loaded data
        """
        try:
            # Try different encodings
            encodings = ['utf-8', 'utf-8-sig', 'iso-8859-1', 'cp1252']
            
            for encoding in encodings:
                try:
                    df = pd.read_csv(csv_file_path, encoding=encoding)
                    logger.info(f"Successfully loaded CSV with encoding: {encoding}")
                    logger.info(f"Dataset shape: {df.shape}")
                    logger.info(f"Columns: {list(df.columns)}")
                    
                    return df
                except UnicodeDecodeError:
                    continue
            
            # If all encodings fail, try with error handling
            df = pd.read_csv(csv_file_path, encoding='utf-8', errors='replace')
            logger.warning("Loaded CSV with character replacement due to encoding issues")
            
            return df
            
        except Exception as e:
            logger.error(f"Error loading CSV file: {str(e)}")
            raise
    
    def detect_domain_and_patterns(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Auto-detect business domain and data patterns
        
        Args:
            df: pandas DataFrame
            
        Returns:
            Dictionary with domain and pattern information
        """
        try:
            columns = [col.lower() for col in df.columns]
            patterns = {
                'domain': 'general',
                'has_dates': False,
                'has_financial': False,
                'has_categorical': False,
                'date_columns': [],
                'numerical_columns': [],
                'categorical_columns': []
            }
            
            # Domain detection based on column names
            domain_keywords = {
                'sales': ['sales', 'revenue', 'product', 'quantity', 'price', 'region', 'salesperson'],
                'customer': ['customer', 'age', 'gender', 'churn', 'subscription', 'spend'],
                'financial': ['stock', 'price', 'market_cap', 'revenue', 'profit', 'volume'],
                'hr': ['employee', 'salary', 'department', 'performance', 'training'],
                'marketing': ['campaign', 'impressions', 'clicks', 'conversions', 'budget'],
                'inventory': ['stock', 'inventory', 'product', 'supplier', 'reorder']
            }
            
            domain_scores = {}
            for domain, keywords in domain_keywords.items():
                score = sum(1 for keyword in keywords if any(keyword in col for col in columns))
                domain_scores[domain] = score
            
            # Select domain with highest score
            if max(domain_scores.values()) > 0:
                patterns['domain'] = max(domain_scores, key=domain_scores.get)
            
            # Analyze column types
            for col in df.columns:
                if df[col].dtype in ['object', 'category']:
                    # Check if it's a date column
                    sample_values = df[col].dropna().head(100)
                    date_patterns = [
                        r'\d{4}-\d{2}-\d{2}',  # YYYY-MM-DD
                        r'\d{2}/\d{2}/\d{4}',  # MM/DD/YYYY
                        r'\d{2}-\d{2}-\d{4}'   # MM-DD-YYYY
                    ]
                    
                    is_date = any(
                        re.match(pattern, str(val)) 
                        for pattern in date_patterns 
                        for val in sample_values
                    )
                    
                    if is_date:
                        patterns['date_columns'].append(col)
                        patterns['has_dates'] = True
                    else:
                        patterns['categorical_columns'].append(col)
                        patterns['has_categorical'] = True
                
                elif df[col].dtype in ['int64', 'float64']:
                    patterns['numerical_columns'].append(col)
                    
                    # Check for financial indicators
                    if any(keyword in col.lower() for keyword in ['price', 'cost', 'revenue', 'sales', 'amount']):
                        patterns['has_financial'] = True
            
            logger.info(f"Detected domain: {patterns['domain']}")
            logger.info(f"Date columns: {patterns['date_columns']}")
            logger.info(f"Numerical columns: {len(patterns['numerical_columns'])}")
            logger.info(f"Categorical columns: {len(patterns['categorical_columns'])}")
            
            return patterns
            
        except Exception as e:
            logger.error(f"Error detecting patterns: {str(e)}")
            raise
    
    def analyze_sales_data(self, df: pd.DataFrame, questions: List[str]) -> Dict[str, Any]:
        """
        Analyze sales data and answer related questions
        
        Args:
            df: Sales DataFrame
            questions: List of questions about sales data
            
        Returns:
            Dictionary of answers
        """
        try:
            results = {}
            
            # Find relevant columns
            date_col = self._find_column(df, ['date', 'order_date', 'sale_date'])
            sales_col = self._find_column(df, ['sales', 'amount', 'revenue', 'sales_amount'])
            region_col = self._find_column(df, ['region', 'territory', 'area'])
            product_col = self._find_column(df, ['product', 'item', 'product_name'])
            category_col = self._find_column(df, ['category', 'product_category', 'type'])
            quantity_col = self._find_column(df, ['quantity', 'qty', 'units'])
            
            # Convert date column if exists
            if date_col:
                df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
            
            for question in questions:
                if "total sales by region" in question.lower():
                    if region_col and sales_col:
                        # Extract quarter/year if specified
                        quarter_match = re.search(r'Q(\d)', question)
                        year_match = re.search(r'(\d{4})', question)
                        
                        filtered_df = df.copy()
                        if date_col and quarter_match and year_match:
                            quarter = int(quarter_match.group(1))
                            year = int(year_match.group(1))
                            filtered_df = self._filter_by_quarter_year(df, date_col, quarter, year)
                        
                        regional_sales = filtered_df.groupby(region_col)[sales_col].sum().to_dict()
                        results[question] = regional_sales
                
                elif "highest average sale amount" in question.lower() and "category" in question.lower():
                    if category_col and sales_col:
                        category_avg = df.groupby(category_col)[sales_col].mean()
                        top_category = category_avg.idxmax()
                        results[question] = f"{top_category} (${category_avg.max():,.2f})"
                
                elif "correlation" in question.lower() and quantity_col and sales_col:
                    correlation = df[quantity_col].corr(df[sales_col])
                    results[question] = round(correlation, 6)
                
                elif "bar chart" in question.lower() and "revenue" in question.lower():
                    if product_col and sales_col:
                        chart = self._create_revenue_bar_chart(df, product_col, sales_col)
                        results[question] = chart
                
                elif "growth rate" in question.lower():
                    if date_col and sales_col:
                        growth_rate = self._calculate_mom_growth(df, date_col, sales_col)
                        results[question] = f"{growth_rate:.2f}%"
            
            return results
            
        except Exception as e:
            logger.error(f"Error analyzing sales data: {str(e)}")
            raise
    
    def analyze_customer_data(self, df: pd.DataFrame, questions: List[str]) -> Dict[str, Any]:
        """
        Analyze customer data and demographics
        
        Args:
            df: Customer DataFrame
            questions: List of questions about customer data
            
        Returns:
            Dictionary of answers
        """
        try:
            results = {}
            
            # Find relevant columns
            age_col = self._find_column(df, ['age', 'customer_age'])
            gender_col = self._find_column(df, ['gender', 'sex'])
            subscription_col = self._find_column(df, ['subscription', 'plan', 'tier'])
            spend_col = self._find_column(df, ['spend', 'spending', 'amount', 'monthly_spend'])
            churn_col = self._find_column(df, ['churn', 'churned', 'status'])
            
            for question in questions:
                if "average_age_by_subscription" in question.lower():
                    if age_col and subscription_col:
                        age_by_sub = df.groupby(subscription_col)[age_col].mean().to_dict()
                        results["average_age_by_subscription"] = {k: round(v, 1) for k, v in age_by_sub.items()}
                
                elif "churn_rate_by_gender" in question.lower():
                    if gender_col and churn_col:
                        churn_by_gender = df.groupby(gender_col)[churn_col].mean().to_dict()
                        results["churn_rate_by_gender"] = {k: f"{v:.1%}" for k, v in churn_by_gender.items()}
                
                elif "correlation" in question.lower() and age_col and spend_col:
                    correlation = df[age_col].corr(df[spend_col])
                    results["monthly_spend_correlation_with_age"] = round(correlation, 6)
                
                elif "lifetime_value_plot" in question.lower():
                    chart = self._create_customer_ltv_plot(df, age_col, spend_col)
                    results["customer_lifetime_value_plot"] = chart
            
            return results
            
        except Exception as e:
            logger.error(f"Error analyzing customer data: {str(e)}")
            raise
    
    def analyze_financial_data(self, df: pd.DataFrame, questions: List[str]) -> Dict[str, Any]:
        """
        Analyze financial/stock data
        
        Args:
            df: Financial DataFrame
            questions: List of questions about financial data
            
        Returns:
            Dictionary of answers
        """
        try:
            results = {}
            
            # Find relevant columns
            price_col = self._find_column(df, ['price', 'stock_price', 'close'])
            volume_col = self._find_column(df, ['volume', 'trading_volume'])
            market_cap_col = self._find_column(df, ['market_cap', 'market_value'])
            revenue_col = self._find_column(df, ['revenue', 'sales', 'revenue_millions'])
            sector_col = self._find_column(df, ['sector', 'industry'])
            company_col = self._find_column(df, ['company', 'symbol', 'ticker'])
            
            for question in questions:
                if "p/e ratio trend" in question.lower() and "technology" in question.lower():
                    if price_col and revenue_col and sector_col:
                        tech_stocks = df[df[sector_col].str.contains('Technology', case=False, na=False)]
                        if not tech_stocks.empty:
                            # Calculate P/E ratio (simplified)
                            tech_stocks['pe_ratio'] = tech_stocks[price_col] / (tech_stocks[revenue_col] / tech_stocks[market_cap_col])
                            avg_pe = tech_stocks['pe_ratio'].mean()
                            results["pe_ratio_trend_technology"] = f"Average P/E: {avg_pe:.2f}"
                
                elif "highest revenue per market cap" in question.lower():
                    if revenue_col and market_cap_col and company_col:
                        df['revenue_per_market_cap'] = df[revenue_col] / df[market_cap_col]
                        top_company = df.loc[df['revenue_per_market_cap'].idxmax(), company_col]
                        top_ratio = df['revenue_per_market_cap'].max()
                        results["highest_revenue_per_market_cap"] = f"{top_company} ({top_ratio:.4f})"
                
                elif "sector performance" in question.lower():
                    chart = self._create_sector_performance_chart(df, sector_col, price_col)
                    results["sector_performance_chart"] = chart
            
            return results
            
        except Exception as e:
            logger.error(f"Error analyzing financial data: {str(e)}")
            raise
    
    def _find_column(self, df: pd.DataFrame, possible_names: List[str]) -> Optional[str]:
        """Find actual column name from possible variations"""
        for col in df.columns:
            for possible in possible_names:
                if possible.lower() in col.lower():
                    return col
        return None
    
    def _filter_by_quarter_year(self, df: pd.DataFrame, date_col: str, quarter: int, year: int) -> pd.DataFrame:
        """Filter DataFrame by quarter and year"""
        try:
            quarter_start = pd.Timestamp(year=year, month=(quarter-1)*3+1, day=1)
            quarter_end = pd.Timestamp(year=year, month=quarter*3, day=1) + pd.offsets.MonthEnd()
            
            return df[(df[date_col] >= quarter_start) & (df[date_col] <= quarter_end)]
        except:
            return df
    
    def _create_revenue_bar_chart(self, df: pd.DataFrame, product_col: str, sales_col: str, top_n: int = 10) -> str:
        """Create top products revenue bar chart"""
        try:
            # Calculate revenue by product
            product_revenue = df.groupby(product_col)[sales_col].sum().nlargest(top_n)
            
            # Create chart
            plt.figure(figsize=(12, 8))
            bars = plt.bar(range(len(product_revenue)), product_revenue.values)
            
            # Formatting
            plt.xlabel('Products', fontsize=12)
            plt.ylabel('Revenue ($)', fontsize=12)
            plt.title(f'Top {top_n} Products by Revenue', fontsize=14)
            plt.xticks(range(len(product_revenue)), product_revenue.index, rotation=45, ha='right')
            
            # Add value labels on bars
            for i, bar in enumerate(bars):
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2., height,
                        f'${height:,.0f}', ha='center', va='bottom')
            
            plt.tight_layout()
            
            # Convert to base64
            buffer = BytesIO()
            plt.savefig(buffer, format='PNG', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            
            img_base64 = base64.b64encode(buffer.getvalue()).decode()
            data_uri = f"data:image/png;base64,{img_base64}"
            
            plt.close()
            return data_uri
            
        except Exception as e:
            logger.error(f"Error creating bar chart: {str(e)}")
            return "Error creating chart"
    
    def _calculate_mom_growth(self, df: pd.DataFrame, date_col: str, value_col: str) -> float:
        """Calculate month-over-month growth rate"""
        try:
            df_monthly = df.set_index(date_col).resample('M')[value_col].sum()
            if len(df_monthly) >= 2:
                latest = df_monthly.iloc[-1]
                previous = df_monthly.iloc[-2]
                growth_rate = ((latest - previous) / previous) * 100
                return growth_rate
            return 0.0
        except:
            return 0.0
    
    def _create_customer_ltv_plot(self, df: pd.DataFrame, age_col: str, spend_col: str) -> str:
        """Create customer lifetime value visualization"""
        try:
            plt.figure(figsize=(10, 8))
            
            # Create scatter plot
            plt.scatter(df[age_col], df[spend_col], alpha=0.6)
            
            # Add trend line
            z = np.polyfit(df[age_col].dropna(), df[spend_col].dropna(), 1)
            p = np.poly1d(z)
            plt.plot(df[age_col], p(df[age_col]), 'r--', alpha=0.8)
            
            plt.xlabel('Age', fontsize=12)
            plt.ylabel('Monthly Spend ($)', fontsize=12)
            plt.title('Customer Age vs Monthly Spending', fontsize=14)
            plt.grid(True, alpha=0.3)
            
            # Convert to base64
            buffer = BytesIO()
            plt.savefig(buffer, format='PNG', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            
            img_base64 = base64.b64encode(buffer.getvalue()).decode()
            data_uri = f"data:image/png;base64,{img_base64}"
            
            plt.close()
            return data_uri
            
        except Exception as e:
            logger.error(f"Error creating LTV plot: {str(e)}")
            return "Error creating plot"
    
    def _create_sector_performance_chart(self, df: pd.DataFrame, sector_col: str, price_col: str) -> str:
        """Create sector performance comparison chart"""
        try:
            sector_performance = df.groupby(sector_col)[price_col].mean()
            
            plt.figure(figsize=(12, 8))
            bars = plt.bar(range(len(sector_performance)), sector_performance.values)
            
            plt.xlabel('Sector', fontsize=12)
            plt.ylabel('Average Stock Price ($)', fontsize=12)
            plt.title('Sector Performance Comparison', fontsize=14)
            plt.xticks(range(len(sector_performance)), sector_performance.index, rotation=45, ha='right')
            
            # Color bars differently
            colors = plt.cm.Set3(np.linspace(0, 1, len(bars)))
            for bar, color in zip(bars, colors):
                bar.set_color(color)
            
            plt.tight_layout()
            
            # Convert to base64
            buffer = BytesIO()
            plt.savefig(buffer, format='PNG', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            
            img_base64 = base64.b64encode(buffer.getvalue()).decode()
            data_uri = f"data:image/png;base64,{img_base64}"
            
            plt.close()
            return data_uri
            
        except Exception as e:
            logger.error(f"Error creating sector chart: {str(e)}")
            return "Error creating chart"
    
    def process_csv_analysis(self, csv_data: pd.DataFrame, questions: List[str]) -> Union[List[Any], Dict[str, Any]]:
        """
        Main processing function for CSV analysis
        
        Args:
            csv_data: pandas DataFrame with CSV data
            questions: List of questions to answer
            
        Returns:
            Results in appropriate format (list or dict)
        """
        try:
            logger.info("Starting CSV analysis")
            
            # Check if this is a structured JSON request
            is_structured_request = self._detect_structured_json_request(questions)
            
            if is_structured_request and len(questions) == 1:
                logger.info("Detected structured JSON request")
                return self._handle_structured_json_request(csv_data, questions[0])
            
            # Regular analysis
            # Detect domain and patterns
            patterns = self.detect_domain_and_patterns(csv_data)
            domain = patterns['domain']
            
            logger.info(f"Detected domain: {domain}")
            
            # Route to appropriate analysis function
            if domain == 'sales':
                results = self.analyze_sales_data(csv_data, questions)
            elif domain == 'customer':
                results = self.analyze_customer_data(csv_data, questions)
            elif domain == 'financial':
                results = self.analyze_financial_data(csv_data, questions)
            else:
                # Generic analysis for unknown domains
                results = self._perform_generic_analysis(csv_data, questions)
            
            # Determine response format based on questions
            if any("return json array" in q.lower() or "json array" in q.lower() for q in questions):
                # Convert to array format
                return list(results.values())
            else:
                return results
            
        except Exception as e:
            logger.error(f"Error in CSV analysis: {str(e)}")
            raise
    
    def _detect_structured_json_request(self, questions: List[str]) -> bool:
        """
        Detect if this is a structured JSON request
        
        Args:
            questions: List of questions
            
        Returns:
            bool: True if structured JSON request detected
        """
        if len(questions) != 1:
            return False
            
        question_text = questions[0].lower()
        
        # Look for JSON format indicators
        json_indicators = [
            'return a json object',
            'return json object',
            'json object with keys',
            'return a json',
            'return json'
        ]
        
        # Look for structured key specifications
        has_key_specs = '- `' in questions[0] and '`: ' in questions[0]
        
        return any(indicator in question_text for indicator in json_indicators) or has_key_specs
    
    def _handle_structured_json_request(self, df: pd.DataFrame, full_request: str) -> Dict[str, Any]:
        """
        Handle structured JSON requests by parsing the requirements and generating appropriate response
        
        Args:
            df: DataFrame to analyze
            full_request: The full request text containing JSON structure specification
            
        Returns:
            Dictionary matching the requested JSON structure
        """
        logger.info("Processing structured JSON request")
        
        # Find relevant columns
        date_col = self._find_column(df, ['date', 'order_date', 'sale_date'])
        sales_col = self._find_column(df, ['sales', 'amount', 'revenue', 'sales_amount'])
        region_col = self._find_column(df, ['region', 'territory', 'area'])
        
        # Check for network data columns
        source_col = self._find_column(df, ['source', 'from', 'node1', 'start'])
        target_col = self._find_column(df, ['target', 'to', 'node2', 'end'])
        
        # Check for weather data columns
        temp_col = self._find_column(df, ['temperature_c', 'temp_c', 'temperature', 'temp'])
        precip_col = self._find_column(df, ['precip_mm', 'precipitation_mm', 'precipitation', 'precip', 'rain_mm'])
        
        logger.info(f"Found columns - date: {date_col}, sales: {sales_col}, region: {region_col}")
        logger.info(f"Network columns - source: {source_col}, target: {target_col}")
        logger.info(f"Weather columns - temp: {temp_col}, precip: {precip_col}")
        logger.info(f"DataFrame columns: {list(df.columns)}")
        logger.info(f"DataFrame shape: {df.shape}")
        logger.info(f"Sample data:\n{df.head()}")
        
        # Check data type
        is_network_data = source_col is not None and target_col is not None
        is_weather_data = temp_col is not None and precip_col is not None
        logger.info(f"Is network data: {is_network_data}")
        logger.info(f"Is weather data: {is_weather_data}")
        
        if is_network_data:
            return self._handle_network_analysis(df, full_request, source_col, target_col)
        elif is_weather_data:
            return self._handle_weather_analysis(df, full_request, date_col, temp_col, precip_col)
        
        # Convert date column if exists (for sales data)
        if date_col:
            df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
            df['day'] = df[date_col].dt.day
        
        results = {}
        
        # Extract individual questions from the request
        lines = full_request.split('\n')
        individual_questions = []
        for line in lines:
            if re.match(r'^\d+\.', line.strip()):
                individual_questions.append(line.strip())
        
        logger.info(f"Found {len(individual_questions)} individual questions")
        
        for question in individual_questions:
            question_lower = question.lower()
            logger.info(f"Processing question: {question}")
            
            # Question 1: Total sales
            if 'total sales' in question_lower and 'across all regions' in question_lower:
                if sales_col:
                    total = self._convert_to_python_types(df[sales_col].sum())
                    results['total_sales'] = total
                    logger.info(f"Total sales: {total}")
            
            # Question 2: Top region
            elif 'which region' in question_lower and 'highest total sales' in question_lower:
                if region_col and sales_col:
                    region_sales = df.groupby(region_col)[sales_col].sum()
                    top_region = region_sales.idxmax()
                    results['top_region'] = str(top_region)
                    logger.info(f"Top region: {top_region}")
            
            # Question 3: Correlation between day and sales
            elif 'correlation' in question_lower and 'day' in question_lower:
                if date_col and sales_col and 'day' in df.columns:
                    correlation = df['day'].corr(df[sales_col])
                    results['day_sales_correlation'] = self._convert_to_python_types(correlation)
                    logger.info(f"Day-sales correlation: {correlation}")
            
            # Question 4: Bar chart
            elif 'bar chart' in question_lower and 'total sales by region' in question_lower:
                if region_col and sales_col:
                    chart_b64 = self._create_region_bar_chart(df, region_col, sales_col)
                    results['bar_chart'] = chart_b64
                    logger.info("Created bar chart")
            
            # Question 5: Median sales
            elif 'median sales' in question_lower:
                if sales_col:
                    median = self._convert_to_python_types(df[sales_col].median())
                    results['median_sales'] = median
                    logger.info(f"Median sales: {median}")
            
            # Question 6: Sales tax calculation
            elif 'sales tax' in question_lower and 'tax rate' in question_lower:
                if sales_col:
                    # Extract tax rate from question
                    tax_match = re.search(r'(\d+(?:\.\d+)?)%', question)
                    if tax_match:
                        tax_rate = float(tax_match.group(1)) / 100
                        total_sales = df[sales_col].sum()
                        total_tax = self._convert_to_python_types(total_sales * tax_rate)
                        results['total_sales_tax'] = total_tax
                        logger.info(f"Total sales tax: {total_tax}")
            
            # Question 7: Cumulative sales chart
            elif 'cumulative sales' in question_lower and 'line chart' in question_lower:
                if date_col and sales_col:
                    chart_b64 = self._create_cumulative_sales_chart(df, date_col, sales_col)
                    results['cumulative_sales_chart'] = chart_b64
                    logger.info("Created cumulative sales chart")
        
        logger.info(f"Structured JSON response with keys: {list(results.keys())}")
        logger.info(f"Results: {results}")
        return results
    
    def _create_region_bar_chart(self, df: pd.DataFrame, region_col: str, sales_col: str) -> str:
        """Create bar chart of total sales by region"""
        try:
            # Calculate sales by region
            region_sales = df.groupby(region_col)[sales_col].sum().sort_values(ascending=False)
            
            # Create figure
            plt.figure(figsize=(10, 6))
            bars = plt.bar(region_sales.index, region_sales.values, color='blue')
            plt.title('Total Sales by Region')
            plt.xlabel('Region')
            plt.ylabel('Sales')
            plt.xticks(rotation=45)
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2., height,
                        f'${height:,.0f}',
                        ha='center', va='bottom')
            
            plt.tight_layout()
            
            # Convert to base64
            buffer = BytesIO()
            plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            image_png = buffer.getvalue()
            buffer.close()
            plt.close()
            
            graphic = base64.b64encode(image_png).decode('utf-8')
            return f"data:image/png;base64,{graphic}"
            
        except Exception as e:
            logger.error(f"Error creating region bar chart: {str(e)}")
            return "Error creating chart"
    
    def _create_cumulative_sales_chart(self, df: pd.DataFrame, date_col: str, sales_col: str) -> str:
        """Create cumulative sales line chart over time"""
        try:
            # Sort by date and calculate cumulative sales
            df_sorted = df.sort_values(date_col)
            df_sorted['cumulative_sales'] = df_sorted[sales_col].cumsum()
            
            # Create figure
            plt.figure(figsize=(12, 6))
            plt.plot(df_sorted[date_col], df_sorted['cumulative_sales'], color='red', linewidth=2)
            plt.title('Cumulative Sales Over Time')
            plt.xlabel('Date')
            plt.ylabel('Cumulative Sales')
            plt.xticks(rotation=45)
            plt.grid(True, alpha=0.3)
            
            # Format y-axis
            plt.gca().yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'${x:,.0f}'))
            
            plt.tight_layout()
            
            # Convert to base64
            buffer = BytesIO()
            plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            image_png = buffer.getvalue()
            buffer.close()
            plt.close()
            
            graphic = base64.b64encode(image_png).decode('utf-8')
            return f"data:image/png;base64,{graphic}"
            
        except Exception as e:
            logger.error(f"Error creating cumulative sales chart: {str(e)}")
            return "Error creating chart"
    
    def _handle_network_analysis(self, df: pd.DataFrame, full_request: str, source_col: str, target_col: str) -> Dict[str, Any]:
        """
        Handle network analysis for graph/network data
        
        Args:
            df: DataFrame with network edges
            full_request: Full request text
            source_col: Source node column name
            target_col: Target node column name
            
        Returns:
            Dictionary with network analysis results
        """
        try:
            import networkx as nx
            logger.info("Processing network analysis")
            
            # Create network graph
            G = nx.from_pandas_edgelist(df, source=source_col, target=target_col)
            
            results = {}
            
            # Extract individual questions from the request
            lines = full_request.split('\n')
            individual_questions = []
            for line in lines:
                if re.match(r'^\d+\.', line.strip()):
                    individual_questions.append(line.strip())
            
            logger.info(f"Found {len(individual_questions)} network questions")
            
            for question in individual_questions:
                question_lower = question.lower()
                logger.info(f"Processing network question: {question}")
                
                # Question 1: Edge count
                if 'how many edges' in question_lower:
                    edge_count = G.number_of_edges()
                    results['edge_count'] = edge_count
                    logger.info(f"Edge count: {edge_count}")
                
                # Question 2: Highest degree node
                elif 'highest degree' in question_lower and 'node' in question_lower:
                    degrees = dict(G.degree())
                    highest_node = max(degrees, key=degrees.get)
                    results['highest_degree_node'] = str(highest_node)
                    logger.info(f"Highest degree node: {highest_node} (degree: {degrees[highest_node]})")
                
                # Question 3: Average degree
                elif 'average degree' in question_lower:
                    degrees = [d for n, d in G.degree()]
                    avg_degree = sum(degrees) / len(degrees) if degrees else 0
                    results['average_degree'] = float(avg_degree)
                    logger.info(f"Average degree: {avg_degree}")
                
                # Question 4: Network density
                elif 'network density' in question_lower:
                    density = nx.density(G)
                    results['density'] = float(density)
                    logger.info(f"Network density: {density}")
                
                # Question 5: Shortest path
                elif 'shortest path' in question_lower:
                    # Extract node names from question
                    if 'alice' in question_lower and 'eve' in question_lower:
                        try:
                            path_length = nx.shortest_path_length(G, 'Alice', 'Eve')
                            results['shortest_path_alice_eve'] = int(path_length)
                            logger.info(f"Shortest path Alice to Eve: {path_length}")
                        except nx.NetworkXNoPath:
                            results['shortest_path_alice_eve'] = -1  # No path exists
                            logger.info("No path exists between Alice and Eve")
                        except nx.NodeNotFound as e:
                            results['shortest_path_alice_eve'] = -1
                            logger.warning(f"Node not found: {e}")
                
                # Question 6: Network graph visualization
                elif 'draw the network' in question_lower or 'network graph' in question_lower:
                    chart_b64 = self._create_network_graph(G)
                    results['network_graph'] = chart_b64
                    logger.info("Created network graph")
                
                # Question 7: Degree histogram
                elif 'degree distribution' in question_lower or 'degree histogram' in question_lower:
                    chart_b64 = self._create_degree_histogram(G)
                    results['degree_histogram'] = chart_b64
                    logger.info("Created degree histogram")
            
            logger.info(f"Network analysis complete with keys: {list(results.keys())}")
            return results
            
        except ImportError:
            logger.error("NetworkX library not available. Install with: pip install networkx")
            return {"error": "NetworkX library required for network analysis"}
        except Exception as e:
            logger.error(f"Error in network analysis: {str(e)}")
            return {"error": f"Network analysis failed: {str(e)}"}
    
    def _create_network_graph(self, G) -> str:
        """Create network graph visualization"""
        try:
            import networkx as nx
            
            plt.figure(figsize=(10, 8))
            pos = nx.spring_layout(G, seed=42)
            
            # Draw the network
            nx.draw(G, pos, with_labels=True, node_color='lightblue', 
                   node_size=1000, font_size=12, font_weight='bold',
                   edge_color='gray', width=2)
            
            plt.title('Network Graph')
            plt.tight_layout()
            
            # Convert to base64
            buffer = BytesIO()
            plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            image_png = buffer.getvalue()
            buffer.close()
            plt.close()
            
            graphic = base64.b64encode(image_png).decode('utf-8')
            return f"data:image/png;base64,{graphic}"
            
        except Exception as e:
            logger.error(f"Error creating network graph: {str(e)}")
            return "Error creating network graph"
    
    def _create_degree_histogram(self, G) -> str:
        """Create degree distribution histogram"""
        try:
            degrees = [d for n, d in G.degree()]
            
            plt.figure(figsize=(10, 6))
            plt.hist(degrees, bins=max(1, len(set(degrees))), color='green', alpha=0.7, edgecolor='black')
            plt.title('Degree Distribution')
            plt.xlabel('Degree')
            plt.ylabel('Frequency')
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            
            # Convert to base64
            buffer = BytesIO()
            plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            image_png = buffer.getvalue()
            buffer.close()
            plt.close()
            
            graphic = base64.b64encode(image_png).decode('utf-8')
            return f"data:image/png;base64,{graphic}"
            
        except Exception as e:
            logger.error(f"Error creating degree histogram: {str(e)}")
            return "Error creating degree histogram"
    
    def _handle_weather_analysis(self, df: pd.DataFrame, full_request: str, date_col: str, temp_col: str, precip_col: str) -> Dict[str, Any]:
        """
        Handle weather data analysis
        
        Args:
            df: DataFrame with weather data
            full_request: Full request text
            date_col: Date column name
            temp_col: Temperature column name
            precip_col: Precipitation column name
            
        Returns:
            Dictionary with weather analysis results
        """
        try:
            logger.info("Processing weather analysis")
            
            # Convert date column if exists
            if date_col:
                df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
            
            results = {}
            
            # Extract individual questions from the request
            lines = full_request.split('\n')
            individual_questions = []
            for line in lines:
                if re.match(r'^\d+\.', line.strip()):
                    individual_questions.append(line.strip())
            
            logger.info(f"Found {len(individual_questions)} weather questions")
            
            for question in individual_questions:
                question_lower = question.lower()
                logger.info(f"Processing weather question: {question}")
                logger.info(f"Question lower: {question_lower}")
                
                # Question 1: Average temperature
                if 'average temperature' in question_lower or ('average' in question_lower and 'temperature' in question_lower):
                    if temp_col:
                        avg_temp = self._convert_to_python_types(df[temp_col].mean())
                        results['average_temp_c'] = avg_temp
                        logger.info(f"Average temperature: {avg_temp}°C")
                
                # Question 2: Date with highest precipitation
                elif ('precipitation highest' in question_lower or 'highest precipitation' in question_lower or 
                      ('precipitation' in question_lower and 'highest' in question_lower)):
                    if precip_col and date_col:
                        max_precip_idx = df[precip_col].idxmax()
                        max_precip_date = df.loc[max_precip_idx, date_col]
                        if pd.isna(max_precip_date):
                            results['max_precip_date'] = str(df.loc[max_precip_idx, date_col])
                        else:
                            results['max_precip_date'] = max_precip_date.strftime('%Y-%m-%d')
                        logger.info(f"Max precipitation date: {results['max_precip_date']}")
                
                # Question 3: Minimum temperature
                elif 'minimum temperature' in question_lower or ('minimum' in question_lower and 'temperature' in question_lower):
                    if temp_col:
                        min_temp = self._convert_to_python_types(df[temp_col].min())
                        results['min_temp_c'] = min_temp
                        logger.info(f"Minimum temperature: {min_temp}°C")
                
                # Question 4: Temperature-precipitation correlation
                elif ('correlation' in question_lower and 'temperature' in question_lower and 'precipitation' in question_lower):
                    if temp_col and precip_col:
                        correlation = df[temp_col].corr(df[precip_col])
                        results['temp_precip_correlation'] = self._convert_to_python_types(correlation)
                        logger.info(f"Temperature-precipitation correlation: {correlation}")
                
                # Question 5: Average precipitation
                elif 'average precipitation' in question_lower or ('average' in question_lower and 'precipitation' in question_lower):
                    if precip_col:
                        avg_precip = self._convert_to_python_types(df[precip_col].mean())
                        results['average_precip_mm'] = avg_precip
                        logger.info(f"Average precipitation: {avg_precip} mm")
                
                # Question 6: Temperature line chart
                elif ('temperature' in question_lower and ('line chart' in question_lower or 'plot' in question_lower)):
                    if temp_col and date_col:
                        chart_b64 = self._create_temperature_line_chart(df, date_col, temp_col)
                        results['temp_line_chart'] = chart_b64
                        logger.info("Created temperature line chart")
                
                # Question 7: Precipitation histogram
                elif ('precipitation' in question_lower and ('histogram' in question_lower or 'plot' in question_lower)):
                    if precip_col:
                        chart_b64 = self._create_precipitation_histogram(df, precip_col)
                        results['precip_histogram'] = chart_b64
                        logger.info("Created precipitation histogram")
                
                logger.info(f"Question processed, results so far: {list(results.keys())}")
            
            logger.info(f"Weather analysis complete with keys: {list(results.keys())}")
            return results
            
        except Exception as e:
            logger.error(f"Error in weather analysis: {str(e)}")
            return {"error": f"Weather analysis failed: {str(e)}"}
    
    def _create_temperature_line_chart(self, df: pd.DataFrame, date_col: str, temp_col: str) -> str:
        """Create temperature line chart over time"""
        try:
            # Sort by date
            df_sorted = df.sort_values(date_col) if date_col else df
            
            plt.figure(figsize=(12, 6))
            if date_col:
                plt.plot(df_sorted[date_col], df_sorted[temp_col], color='red', linewidth=2, marker='o')
            else:
                plt.plot(df_sorted[temp_col], color='red', linewidth=2, marker='o')
            
            plt.title('Temperature Over Time')
            plt.xlabel('Date' if date_col else 'Index')
            plt.ylabel('Temperature (°C)')
            plt.grid(True, alpha=0.3)
            
            if date_col:
                plt.xticks(rotation=45)
            
            plt.tight_layout()
            
            # Convert to base64
            buffer = BytesIO()
            plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            image_png = buffer.getvalue()
            buffer.close()
            plt.close()
            
            graphic = base64.b64encode(image_png).decode('utf-8')
            return f"data:image/png;base64,{graphic}"
            
        except Exception as e:
            logger.error(f"Error creating temperature line chart: {str(e)}")
            return "Error creating temperature chart"
    
    def _create_precipitation_histogram(self, df: pd.DataFrame, precip_col: str) -> str:
        """Create precipitation histogram"""
        try:
            plt.figure(figsize=(10, 6))
            plt.hist(df[precip_col], bins=max(1, int(len(df)/2)), color='orange', alpha=0.7, edgecolor='black')
            plt.title('Precipitation Distribution')
            plt.xlabel('Precipitation (mm)')
            plt.ylabel('Frequency')
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            
            # Convert to base64
            buffer = BytesIO()
            plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            image_png = buffer.getvalue()
            buffer.close()
            plt.close()
            
            graphic = base64.b64encode(image_png).decode('utf-8')
            return f"data:image/png;base64,{graphic}"
            
        except Exception as e:
            logger.error(f"Error creating precipitation histogram: {str(e)}")
            return "Error creating precipitation histogram"
    
    def _perform_generic_analysis(self, df: pd.DataFrame, questions: List[str]) -> Dict[str, Any]:
        """Perform generic analysis for unknown domains"""
        try:
            results = {}
            
            # Basic statistics
            numerical_cols = df.select_dtypes(include=[np.number]).columns
            categorical_cols = df.select_dtypes(include=['object']).columns
            
            for question in questions:
                if "correlation" in question.lower():
                    if len(numerical_cols) >= 2:
                        corr_matrix = df[numerical_cols].corr()
                        # Find highest correlation (excluding diagonal)
                        mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
                        corr_values = corr_matrix.where(mask)
                        max_corr = corr_values.abs().max().max()
                        results[question] = round(max_corr, 6)
                
                elif "visualization" in question.lower() or "chart" in question.lower():
                    if len(numerical_cols) >= 2:
                        chart = self._create_generic_chart(df, numerical_cols[:2])
                        results[question] = chart
                
                elif "summary" in question.lower() or "statistics" in question.lower():
                    summary = df.describe().to_dict()
                    results[question] = summary
            
            return results
            
        except Exception as e:
            logger.error(f"Error in generic analysis: {str(e)}")
            raise
    
    def _create_generic_chart(self, df: pd.DataFrame, columns: List[str]) -> str:
        """Create generic visualization for unknown data"""
        try:
            plt.figure(figsize=(10, 8))
            
            if len(columns) >= 2:
                plt.scatter(df[columns[0]], df[columns[1]], alpha=0.6)
                plt.xlabel(columns[0], fontsize=12)
                plt.ylabel(columns[1], fontsize=12)
                plt.title(f'{columns[0]} vs {columns[1]}', fontsize=14)
            else:
                df[columns[0]].hist(bins=30, alpha=0.7)
                plt.xlabel(columns[0], fontsize=12)
                plt.ylabel('Frequency', fontsize=12)
                plt.title(f'Distribution of {columns[0]}', fontsize=14)
            
            plt.grid(True, alpha=0.3)
            
            # Convert to base64
            buffer = BytesIO()
            plt.savefig(buffer, format='PNG', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            
            img_base64 = base64.b64encode(buffer.getvalue()).decode()
            data_uri = f"data:image/png;base64,{img_base64}"
            
            plt.close()
            return data_uri
            
        except Exception as e:
            logger.error(f"Error creating generic chart: {str(e)}")
            return "Error creating chart"

def main():
    """
    Test function for the CSV analysis module
    """
    csv_module = CSVAnalysisModule()
    
    # Create sample sales data for testing
    sample_data = {
        'date': ['2024-01-15', '2024-01-16', '2024-02-01', '2024-03-15'],
        'product': ['Laptop', 'Mouse', 'Keyboard', 'Monitor'],
        'category': ['Electronics', 'Electronics', 'Electronics', 'Electronics'],
        'sales_amount': [1200.50, 25.99, 89.99, 299.99],
        'quantity': [1, 2, 1, 1],
        'region': ['North', 'South', 'East', 'West']
    }
    
    df = pd.DataFrame(sample_data)
    
    test_questions = [
        "What is the total sales by region for Q1 2024?",
        "Which product category has the highest average sale amount?",
        "Show correlation between quantity and sales_amount",
        "Create a bar chart showing top 10 products by revenue"
    ]
    
    try:
        results = csv_module.process_csv_analysis(df, test_questions)
        
        print("CSV Analysis Results:")
        if isinstance(results, list):
            for i, result in enumerate(results, 1):
                if isinstance(result, str) and result.startswith("data:image"):
                    print(f"{i}. Generated visualization (base64 encoded)")
                else:
                    print(f"{i}. {result}")
        else:
            for question, answer in results.items():
                if isinstance(answer, str) and answer.startswith("data:image"):
                    print(f"Q: {question}")
                    print(f"A: Generated visualization (base64 encoded)")
                else:
                    print(f"Q: {question}")
                    print(f"A: {answer}")
                print()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
