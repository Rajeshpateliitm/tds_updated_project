"""
Database Module for Data Analyst Agent
Handles S3 Parquet files, DuckDB queries, and database-based analysis
"""

import duckdb
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import List, Dict, Any, Optional, Tuple
import base64
from io import BytesIO
import logging
from datetime import datetime, timedelta
import re
from scipy import stats

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseModule:
    """
    Comprehensive database module for querying S3 Parquet files and performing analysis
    """
    
    def __init__(self):
        self.conn = None
        self._initialize_duckdb()
    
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
    
    def _initialize_duckdb(self):
        """Initialize DuckDB connection with required extensions"""
        try:
            self.conn = duckdb.connect()
            
            # Install and load required extensions
            self.conn.execute("INSTALL httpfs")
            self.conn.execute("LOAD httpfs")
            self.conn.execute("INSTALL parquet")
            self.conn.execute("LOAD parquet")
            
            # Configure S3 settings if needed (can be extended for authenticated access)
            # self.conn.execute("SET s3_region='ap-south-1'")
            
            logger.info("DuckDB initialized successfully with httpfs and parquet extensions")
            
        except Exception as e:
            logger.error(f"Error initializing DuckDB: {str(e)}")
            raise
    
    def execute_query(self, query: str, parameters: Dict = None) -> pd.DataFrame:
        """
        Execute SQL query and return results as DataFrame
        
        Args:
            query: SQL query string
            parameters: Query parameters (optional)
            
        Returns:
            pandas DataFrame with query results
        """
        try:
            logger.info(f"Executing query: {query[:100]}...")
            
            if parameters:
                result = self.conn.execute(query, parameters).fetchdf()
            else:
                result = self.conn.execute(query).fetchdf()
            
            logger.info(f"Query returned {len(result)} rows and {len(result.columns)} columns")
            return result
            
        except Exception as e:
            logger.error(f"Error executing query: {str(e)}")
            raise
    
    def query_indian_court_data(self, table_pattern: str, filters: Dict = None) -> pd.DataFrame:
        """
        Query Indian High Court judgment data from S3 Parquet files
        
        Args:
            table_pattern: S3 path pattern for parquet files
            filters: Additional filters to apply
            
        Returns:
            DataFrame with court data
        """
        try:
            base_query = f"""
            SELECT * FROM read_parquet('{table_pattern}')
            """
            
            # Add filters if provided
            where_clauses = []
            if filters:
                for column, condition in filters.items():
                    if isinstance(condition, dict):
                        if 'min' in condition:
                            where_clauses.append(f"{column} >= {condition['min']}")
                        if 'max' in condition:
                            where_clauses.append(f"{column} <= {condition['max']}")
                        if 'equals' in condition:
                            where_clauses.append(f"{column} = '{condition['equals']}'")
                        if 'in' in condition:
                            values = "', '".join(condition['in'])
                            where_clauses.append(f"{column} IN ('{values}')")
                    else:
                        where_clauses.append(f"{column} = '{condition}'")
            
            if where_clauses:
                base_query += " WHERE " + " AND ".join(where_clauses)
            
            return self.execute_query(base_query)
            
        except Exception as e:
            logger.error(f"Error querying Indian court data: {str(e)}")
            raise
    
    def count_court_decisions(self, year_range: Tuple[int, int] = (2019, 2022)) -> pd.DataFrame:
        """
        Count court decisions by court and year range
        
        Args:
            year_range: Tuple of (start_year, end_year)
            
        Returns:
            DataFrame with court decision counts
        """
        try:
            start_year, end_year = year_range
            
            query = f"""
            SELECT 
                court,
                COUNT(*) as total_cases,
                COUNT(CASE WHEN disposal_nature IS NOT NULL THEN 1 END) as disposed_cases
            FROM read_parquet('s3://indian-high-court-judgments/metadata/parquet/year=*/court=*/bench=*/metadata.parquet?s3_region=ap-south-1')
            WHERE year >= {start_year} AND year <= {end_year}
            GROUP BY court
            ORDER BY disposed_cases DESC
            """
            
            result = self.execute_query(query)
            logger.info(f"Found court decision data for {len(result)} courts")
            
            return result
            
        except Exception as e:
            logger.error(f"Error counting court decisions: {str(e)}")
            raise
    
    def analyze_case_delays(self, court_code: str = "33_10") -> pd.DataFrame:
        """
        Analyze case delays by calculating days between registration and decision
        
        Args:
            court_code: Specific court to analyze
            
        Returns:
            DataFrame with delay analysis by year
        """
        try:
            query = f"""
            SELECT 
                year,
                court,
                date_of_registration,
                decision_date,
                CASE 
                    WHEN decision_date IS NOT NULL AND date_of_registration IS NOT NULL 
                    THEN decision_date::DATE - date_of_registration::DATE 
                    ELSE NULL 
                END as delay_days
            FROM read_parquet('s3://indian-high-court-judgments/metadata/parquet/year=*/court=*/bench=*/metadata.parquet?s3_region=ap-south-1')
            WHERE court = '{court_code}'
            AND decision_date IS NOT NULL 
            AND date_of_registration IS NOT NULL
            ORDER BY year, decision_date
            """
            
            result = self.execute_query(query)
            
            # Clean and convert dates if needed
            result['delay_days'] = pd.to_numeric(result['delay_days'], errors='coerce')
            result = result.dropna(subset=['delay_days'])
            
            logger.info(f"Analyzed case delays for {len(result)} cases in court {court_code}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing case delays: {str(e)}")
            raise
    
    def calculate_delay_regression(self, delay_data: pd.DataFrame) -> Dict[str, float]:
        """
        Calculate regression slope for case delays over time
        
        Args:
            delay_data: DataFrame with year and delay_days columns
            
        Returns:
            Dictionary with regression statistics
        """
        try:
            # Group by year and calculate average delay
            yearly_delays = delay_data.groupby('year')['delay_days'].mean().reset_index()
            
            if len(yearly_delays) < 2:
                raise ValueError("Insufficient data for regression analysis")
            
            # Perform linear regression
            slope, intercept, r_value, p_value, std_err = stats.linregress(
                yearly_delays['year'], 
                yearly_delays['delay_days']
            )
            
            regression_stats = {
                'slope': round(slope, 6),
                'intercept': round(intercept, 2),
                'r_squared': round(r_value**2, 6),
                'p_value': round(p_value, 6),
                'std_error': round(std_err, 6)
            }
            
            logger.info(f"Regression analysis - Slope: {slope:.6f}, R²: {r_value**2:.6f}")
            
            return regression_stats
            
        except Exception as e:
            logger.error(f"Error calculating regression: {str(e)}")
            raise
    
    def create_delay_scatterplot(self, delay_data: pd.DataFrame) -> str:
        """
        Create scatterplot showing year vs average delay days with regression line
        
        Args:
            delay_data: DataFrame with year and delay_days columns
            
        Returns:
            Base64 encoded PNG image as data URI
        """
        try:
            # Group by year and calculate statistics
            yearly_stats = delay_data.groupby('year')['delay_days'].agg(['mean', 'count']).reset_index()
            yearly_stats.columns = ['year', 'avg_delay_days', 'case_count']
            
            if len(yearly_stats) < 2:
                raise ValueError("Insufficient data for plotting")
            
            # Create figure
            plt.figure(figsize=(12, 8))
            
            # Scatter plot with point sizes based on case count
            scatter = plt.scatter(
                yearly_stats['year'], 
                yearly_stats['avg_delay_days'],
                s=yearly_stats['case_count']/10,  # Scale point size
                alpha=0.7,
                c='blue',
                label='Average Delay Days'
            )
            
            # Regression line
            slope, intercept, r_value, _, _ = stats.linregress(
                yearly_stats['year'], 
                yearly_stats['avg_delay_days']
            )
            
            x_line = np.linspace(yearly_stats['year'].min(), yearly_stats['year'].max(), 100)
            y_line = slope * x_line + intercept
            
            plt.plot(x_line, y_line, 'r-', linewidth=2, 
                    label=f'Regression Line (slope={slope:.2f})')
            
            # Formatting
            plt.xlabel('Year', fontsize=12)
            plt.ylabel('Average Delay Days', fontsize=12)
            plt.title('Court Case Delays Over Time', fontsize=14)
            plt.legend()
            plt.grid(True, alpha=0.3)
            
            # Add text box with statistics
            textstr = f'Slope: {slope:.2f} days/year\nR² = {r_value**2:.3f}'
            props = dict(boxstyle='round', facecolor='wheat', alpha=0.5)
            plt.text(0.05, 0.95, textstr, transform=plt.gca().transAxes, 
                    fontsize=10, verticalalignment='top', bbox=props)
            
            # Save to base64
            buffer = BytesIO()
            plt.savefig(buffer, format='PNG', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            
            # Convert to base64
            img_base64 = base64.b64encode(buffer.getvalue()).decode()
            data_uri = f"data:image/png;base64,{img_base64}"
            
            plt.close()  # Clean up
            
            # Check size
            size_kb = len(img_base64) * 3/4 / 1024
            logger.info(f"Generated delay scatterplot: {size_kb:.1f} KB")
            
            return data_uri
            
        except Exception as e:
            logger.error(f"Error creating delay scatterplot: {str(e)}")
            raise
    
    def get_court_with_most_disposals(self, year_range: Tuple[int, int] = (2019, 2022)) -> str:
        """
        Find court with most case disposals in given year range
        
        Args:
            year_range: Tuple of (start_year, end_year)
            
        Returns:
            Name of court with most disposals
        """
        try:
            court_data = self.count_court_decisions(year_range)
            
            if court_data.empty:
                return "No data found"
            
            top_court = court_data.iloc[0]  # Already sorted by disposed_cases DESC
            court_name = top_court['court']
            disposed_count = top_court['disposed_cases']
            
            logger.info(f"Top court: {court_name} with {disposed_count} disposals")
            
            return f"{court_name} ({disposed_count:,} cases)"
            
        except Exception as e:
            logger.error(f"Error finding top court: {str(e)}")
            raise
    
    def process_indian_court_analysis(self, questions: List[str]) -> Dict[str, Any]:
        """
        Main processing function for Indian court database analysis
        
        Args:
            questions: List of questions to answer
            
        Returns:
            Dictionary of answers corresponding to questions
        """
        try:
            logger.info("Processing Indian Court database analysis")
            
            results = {}
            
            for question in questions:
                if "high court disposed the most cases" in question.lower():
                    # Extract year range if specified
                    year_match = re.search(r'(\d{4})\s*-\s*(\d{4})', question)
                    if year_match:
                        start_year = int(year_match.group(1))
                        end_year = int(year_match.group(2))
                        year_range = (start_year, end_year)
                    else:
                        year_range = (2019, 2022)  # Default
                    
                    top_court = self.get_court_with_most_disposals(year_range)
                    results["Which high court disposed the most cases from 2019 - 2022?"] = top_court
                
                elif "regression slope" in question.lower() and "33_10" in question:
                    # Analyze case delays for specific court
                    delay_data = self.analyze_case_delays("33_10")
                    regression_stats = self.calculate_delay_regression(delay_data)
                    slope = regression_stats['slope']
                    
                    results["What's the regression slope of the date_of_registration - decision_date by year in the court=33_10?"] = slope
                
                elif "plot" in question.lower() and "scatterplot" in question.lower():
                    # Create delay visualization
                    delay_data = self.analyze_case_delays("33_10")
                    chart = self.create_delay_scatterplot(delay_data)
                    
                    results["Plot the year and # of days of delay from the above question as a scatterplot with a regression line. Encode as a base64 data URI under 100,000 characters"] = chart
            
            logger.info(f"Analysis complete. Generated {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"Error in Indian court analysis: {str(e)}")
            raise
    
    def query_custom_database(self, connection_string: str, query: str) -> pd.DataFrame:
        """
        Execute custom database queries (extensible for other databases)
        
        Args:
            connection_string: Database connection details
            query: SQL query to execute
            
        Returns:
            DataFrame with query results
        """
        try:
            # This can be extended to support PostgreSQL, MySQL, etc.
            # For now, focusing on DuckDB and S3 Parquet files
            
            if "s3://" in connection_string:
                # S3 Parquet file query
                modified_query = query.replace("FROM table", f"FROM read_parquet('{connection_string}')")
                return self.execute_query(modified_query)
            else:
                # Direct query execution
                return self.execute_query(query)
                
        except Exception as e:
            logger.error(f"Error in custom database query: {str(e)}")
            raise
    
    def close_connection(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            logger.info("Database connection closed")

def main():
    """
    Test function for the database module
    """
    db_module = DatabaseModule()
    
    try:
        # Test questions
        test_questions = [
            "Which high court disposed the most cases from 2019 - 2022?",
            "What's the regression slope of the date_of_registration - decision_date by year in the court=33_10?",
            "Plot the year and # of days of delay from the above question as a scatterplot with a regression line."
        ]
        
        results = db_module.process_indian_court_analysis(test_questions)
        
        print("Indian Court Database Analysis Results:")
        for question, answer in results.items():
            if isinstance(answer, str) and answer.startswith("data:image"):
                print(f"Q: {question}")
                print(f"A: Generated visualization (base64 encoded)")
                print()
            else:
                print(f"Q: {question}")
                print(f"A: {answer}")
                print()
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        db_module.close_connection()

if __name__ == "__main__":
    main()
