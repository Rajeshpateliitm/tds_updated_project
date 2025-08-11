"""
Web Scraping Module for Data Analyst Agent
Handles Wikipedia scraping, general web scraping, and related data analysis
"""

import requests
from bs4 import BeautifulSoup
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from urllib.parse import urljoin, urlparse
import re
from typing import List, Dict, Any, Optional, Tuple
import base64
from io import BytesIO
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WebScrapingModule:
    """
    Comprehensive web scraping module for data analysis tasks
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
    def scrape_wikipedia_tables(self, url: str, table_index: int = 0) -> pd.DataFrame:
        """
        Scrape tables from Wikipedia pages
        
        Args:
            url: Wikipedia URL to scrape
            table_index: Index of table to extract (default: first table)
        
        Returns:
            pandas DataFrame with extracted data
        """
        try:
            logger.info(f"Scraping Wikipedia table from: {url}")
            
            response = self.session.get(url)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all tables
            tables = soup.find_all('table', {'class': 'wikitable'})
            
            if not tables:
                # Try alternative table classes
                tables = soup.find_all('table')
                
            if not tables or table_index >= len(tables):
                raise ValueError(f"No suitable table found at index {table_index}")
            
            # Extract table data
            table = tables[table_index]
            headers = []
            rows = []
            
            # Get headers
            header_row = table.find('tr')
            if header_row:
                headers = [th.get_text(strip=True) for th in header_row.find_all(['th', 'td'])]
            
            # Get data rows
            for row in table.find_all('tr')[1:]:  # Skip header row
                cols = row.find_all(['td', 'th'])
                row_data = []
                for col in cols:
                    # Clean text and remove references
                    text = col.get_text(strip=True)
                    text = re.sub(r'\[[^\]]*\]', '', text)  # Remove [1], [2] references
                    text = re.sub(r'\s+', ' ', text)  # Clean whitespace
                    row_data.append(text)
                
                if row_data:
                    rows.append(row_data)
            
            # Create DataFrame
            if headers and rows:
                # Ensure all rows have same length as headers
                max_cols = len(headers)
                cleaned_rows = []
                for row in rows:
                    # Pad or truncate row to match headers
                    if len(row) < max_cols:
                        row.extend([''] * (max_cols - len(row)))
                    elif len(row) > max_cols:
                        row = row[:max_cols]
                    cleaned_rows.append(row)
                
                df = pd.DataFrame(cleaned_rows, columns=headers)
                logger.info(f"Successfully extracted {len(df)} rows and {len(df.columns)} columns")
                return df
            else:
                raise ValueError("Could not extract table structure")
                
        except Exception as e:
            logger.error(f"Error scraping Wikipedia table: {str(e)}")
            raise
    
    def extract_movie_financial_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and process movie financial data from Wikipedia
        
        Args:
            df: Raw DataFrame from Wikipedia scraping
            
        Returns:
            Cleaned DataFrame with numerical financial data
        """
        try:
            # Make a copy to avoid modifying original
            clean_df = df.copy()
            
            # Common column name variations for movie data
            revenue_cols = ['Worldwide gross', 'Total gross', 'Box office', 'Gross', 'Revenue']
            rank_cols = ['Rank', 'Position', '#', 'No.']
            peak_cols = ['Peak', 'Highest position', 'Best position']
            year_cols = ['Year', 'Release year', 'Released']
            title_cols = ['Film', 'Title', 'Movie', 'Name']
            
            # Find actual column names
            actual_revenue_col = self._find_column(clean_df.columns, revenue_cols)
            actual_rank_col = self._find_column(clean_df.columns, rank_cols)
            actual_peak_col = self._find_column(clean_df.columns, peak_cols)
            actual_year_col = self._find_column(clean_df.columns, year_cols)
            actual_title_col = self._find_column(clean_df.columns, title_cols)
            
            # Clean revenue data
            if actual_revenue_col:
                clean_df[actual_revenue_col] = clean_df[actual_revenue_col].apply(self._extract_revenue)
            
            # Clean rank data
            if actual_rank_col:
                clean_df[actual_rank_col] = clean_df[actual_rank_col].apply(self._extract_number)
            
            # Clean peak data
            if actual_peak_col:
                clean_df[actual_peak_col] = clean_df[actual_peak_col].apply(self._extract_number)
            
            # Clean year data
            if actual_year_col:
                clean_df[actual_year_col] = clean_df[actual_year_col].apply(self._extract_year)
            
            # Remove rows with missing critical data
            critical_cols = [col for col in [actual_revenue_col, actual_rank_col] if col]
            if critical_cols:
                clean_df = clean_df.dropna(subset=critical_cols)
            
            logger.info(f"Cleaned movie data: {len(clean_df)} valid records")
            return clean_df
            
        except Exception as e:
            logger.error(f"Error cleaning movie data: {str(e)}")
            raise
    
    def _find_column(self, columns: List[str], possible_names: List[str]) -> Optional[str]:
        """Find actual column name from possible variations"""
        for col in columns:
            for possible in possible_names:
                if possible.lower() in col.lower():
                    return col
        return None
    
    def _extract_revenue(self, text: str) -> Optional[float]:
        """Extract revenue amount from text (handles billions, millions, currency symbols)"""
        if pd.isna(text) or not text:
            return None
        
        try:
            # Remove currency symbols and extra text
            clean_text = re.sub(r'[,$€£¥]', '', str(text))
            
            # Look for number patterns
            billion_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:billion|bn|b)', clean_text, re.IGNORECASE)
            million_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:million|mn|m)', clean_text, re.IGNORECASE)
            number_match = re.search(r'(\d+(?:,\d{3})*(?:\.\d+)?)', clean_text)
            
            if billion_match:
                return float(billion_match.group(1)) * 1_000_000_000
            elif million_match:
                return float(million_match.group(1)) * 1_000_000
            elif number_match:
                # Remove commas and convert
                return float(number_match.group(1).replace(',', ''))
        except:
            pass
        
        return None
    
    def _extract_number(self, text: str) -> Optional[int]:
        """Extract simple number from text"""
        if pd.isna(text) or not text:
            return None
        
        try:
            number_match = re.search(r'(\d+)', str(text))
            if number_match:
                return int(number_match.group(1))
        except:
            pass
        
        return None
    
    def _extract_year(self, text: str) -> Optional[int]:
        """Extract year from text"""
        if pd.isna(text) or not text:
            return None
        
        try:
            year_match = re.search(r'(19|20)\d{2}', str(text))
            if year_match:
                return int(year_match.group(0))
        except:
            pass
        
        return None
    
    def analyze_billion_dollar_movies(self, df: pd.DataFrame, revenue_col: str, year_col: str, cutoff_year: int = 2000) -> int:
        """
        Count movies that grossed $2+ billion before specified year
        
        Args:
            df: DataFrame with movie data
            revenue_col: Column name containing revenue data
            year_col: Column name containing year data
            cutoff_year: Year cutoff for analysis
            
        Returns:
            Count of movies meeting criteria
        """
        try:
            if revenue_col not in df.columns or year_col not in df.columns:
                raise ValueError("Required columns not found in DataFrame")
            
            # Filter for movies before cutoff year with revenue >= 2 billion
            filtered_df = df[
                (df[year_col] < cutoff_year) & 
                (df[revenue_col] >= 2_000_000_000)
            ]
            
            count = len(filtered_df)
            logger.info(f"Found {count} movies grossing $2B+ before {cutoff_year}")
            
            return count
            
        except Exception as e:
            logger.error(f"Error analyzing billion dollar movies: {str(e)}")
            raise
    
    def find_earliest_high_grossing_film(self, df: pd.DataFrame, revenue_col: str, year_col: str, title_col: str, threshold: float = 1.5e9) -> str:
        """
        Find earliest film that grossed over specified threshold
        
        Args:
            df: DataFrame with movie data
            revenue_col: Column name containing revenue data
            year_col: Column name containing year data
            title_col: Column name containing movie titles
            threshold: Revenue threshold (default: $1.5 billion)
            
        Returns:
            Title of earliest qualifying film
        """
        try:
            # Filter for movies above threshold
            high_grossing = df[df[revenue_col] >= threshold]
            
            if high_grossing.empty:
                return "No films found above threshold"
            
            # Find earliest
            earliest = high_grossing.loc[high_grossing[year_col].idxmin()]
            title = earliest[title_col]
            
            logger.info(f"Earliest film grossing ${threshold:,.0f}+: {title}")
            return title
            
        except Exception as e:
            logger.error(f"Error finding earliest high-grossing film: {str(e)}")
            raise
    
    def calculate_rank_peak_correlation(self, df: pd.DataFrame, rank_col: str, peak_col: str) -> float:
        """
        Calculate correlation between Rank and Peak columns
        
        Args:
            df: DataFrame with movie data
            rank_col: Column name containing rank data
            peak_col: Column name containing peak data
            
        Returns:
            Correlation coefficient
        """
        try:
            # Ensure both columns exist and have numeric data
            if rank_col not in df.columns or peak_col not in df.columns:
                raise ValueError("Required columns not found")
            
            # Drop rows with missing values
            clean_df = df[[rank_col, peak_col]].dropna()
            
            if len(clean_df) < 2:
                raise ValueError("Insufficient data for correlation")
            
            correlation = clean_df[rank_col].corr(clean_df[peak_col])
            logger.info(f"Rank-Peak correlation: {correlation:.6f}")
            
            return round(correlation, 6)
            
        except Exception as e:
            logger.error(f"Error calculating correlation: {str(e)}")
            raise
    
    def create_rank_peak_scatterplot(self, df: pd.DataFrame, rank_col: str, peak_col: str) -> str:
        """
        Create scatterplot of Rank vs Peak with dotted red regression line
        
        Args:
            df: DataFrame with movie data
            rank_col: Column name containing rank data
            peak_col: Column name containing peak data
            
        Returns:
            Base64 encoded PNG image as data URI
        """
        try:
            # Clean data
            clean_df = df[[rank_col, peak_col]].dropna()
            
            if len(clean_df) < 2:
                raise ValueError("Insufficient data for plotting")
            
            # Create figure
            plt.figure(figsize=(10, 8))
            
            # Scatter plot
            plt.scatter(clean_df[rank_col], clean_df[peak_col], alpha=0.6, s=50)
            
            # Regression line
            z = np.polyfit(clean_df[rank_col], clean_df[peak_col], 1)
            p = np.poly1d(z)
            x_line = np.linspace(clean_df[rank_col].min(), clean_df[rank_col].max(), 100)
            plt.plot(x_line, p(x_line), 'r:', linewidth=2, label=f'Regression Line (y={z[0]:.3f}x+{z[1]:.3f})')
            
            # Formatting
            plt.xlabel(rank_col, fontsize=12)
            plt.ylabel(peak_col, fontsize=12)
            plt.title(f'{rank_col} vs {peak_col} Scatterplot', fontsize=14)
            plt.legend()
            plt.grid(True, alpha=0.3)
            
            # Save to base64
            buffer = BytesIO()
            plt.savefig(buffer, format='PNG', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            
            # Convert to base64
            img_base64 = base64.b64encode(buffer.getvalue()).decode()
            data_uri = f"data:image/png;base64,{img_base64}"
            
            plt.close()  # Clean up
            
            # Check size (should be under 100KB)
            size_kb = len(img_base64) * 3/4 / 1024  # Approximate size in KB
            logger.info(f"Generated scatterplot: {size_kb:.1f} KB")
            
            if size_kb > 100:
                logger.warning("Image size exceeds 100KB limit")
            
            return data_uri
            
        except Exception as e:
            logger.error(f"Error creating scatterplot: {str(e)}")
            raise
    
    def process_wikipedia_movies_analysis(self, questions: List[str]) -> List[Any]:
        """
        Main processing function for Wikipedia movie analysis
        
        Args:
            questions: List of questions to answer
            
        Returns:
            List of answers corresponding to questions
        """
        try:
            # Extract Wikipedia URL from questions
            url = "https://en.wikipedia.org/wiki/List_of_highest-grossing_films"
            for question in questions:
                if "wikipedia.org" in question.lower():
                    url_match = re.search(r'https://[^\s]+', question)
                    if url_match:
                        url = url_match.group(0)
                        break
            
            logger.info(f"Processing Wikipedia movies analysis from: {url}")
            
            # Scrape data
            raw_df = self.scrape_wikipedia_tables(url)
            clean_df = self.extract_movie_financial_data(raw_df)
            
            # Find column names
            revenue_col = self._find_column(clean_df.columns, ['Worldwide gross', 'Total gross', 'Box office', 'Gross'])
            rank_col = self._find_column(clean_df.columns, ['Rank', 'Position', '#'])
            peak_col = self._find_column(clean_df.columns, ['Peak', 'Highest position'])
            year_col = self._find_column(clean_df.columns, ['Year', 'Release year'])
            title_col = self._find_column(clean_df.columns, ['Film', 'Title', 'Movie'])
            
            # Check if required columns exist
            missing_cols = []
            if not revenue_col:
                missing_cols.append("revenue")
            if not rank_col:
                missing_cols.append("rank") 
            if not year_col:
                missing_cols.append("year")
            if not title_col:
                missing_cols.append("title")
                
            if missing_cols:
                raise ValueError(f"Could not identify required columns: {', '.join(missing_cols)}")
            
            logger.info(f"Identified columns - Revenue: {revenue_col}, Rank: {rank_col}, Peak: {peak_col}, Year: {year_col}, Title: {title_col}")
            
            logger.info(f"Processing {len(questions)} questions:")
            for i, q in enumerate(questions, 1):
                logger.info(f"  Q{i}: {q}")
            
            results = []
            
            for i, question in enumerate(questions, 1):
                logger.info(f"Processing question {i}: {question}")
                if "2 bn movies" in question.lower() and "before 2000" in question.lower():
                    # Question 1: $2B movies before 2000
                    count = self.analyze_billion_dollar_movies(clean_df, revenue_col, year_col, 2000)
                    results.append(count)
                    logger.info(f"  -> Added result for Q{i}: {count}")
                    
                elif "earliest film" in question.lower() and "1.5 bn" in question.lower():
                    # Question 2: Earliest film over $1.5B
                    title = self.find_earliest_high_grossing_film(clean_df, revenue_col, year_col, title_col, 1.5e9)
                    results.append(title)
                    logger.info(f"  -> Added result for Q{i}: {title}")
                    
                elif "correlation" in question.lower() and "rank" in question.lower() and "peak" in question.lower():
                    # Question 3: Rank-Peak correlation
                    if peak_col:
                        correlation = self.calculate_rank_peak_correlation(clean_df, rank_col, peak_col)
                        results.append(correlation)
                        logger.info(f"  -> Added result for Q{i}: correlation = {correlation}")
                    else:
                        results.append("Peak column not found")
                        logger.info(f"  -> Added result for Q{i}: Peak column not found")
                        
                elif "scatterplot" in question.lower() and "regression line" in question.lower():
                    # Question 4: Scatterplot visualization
                    if peak_col:
                        chart = self.create_rank_peak_scatterplot(clean_df, rank_col, peak_col)
                        results.append(chart)
                        logger.info(f"  -> Added result for Q{i}: chart generated ({len(chart) if isinstance(chart, str) else 'N/A'} chars)")
                    else:
                        results.append("Peak column not found")
                        logger.info(f"  -> Added result for Q{i}: Peak column not found")
                else:
                    logger.info(f"  -> No match found for Q{i}, skipping")
            
            logger.info(f"Analysis complete. Generated {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"Error in Wikipedia movies analysis: {str(e)}")
            raise

def main():
    """
    Test function for the web scraping module
    """
    scraper = WebScrapingModule()
    
    # Test questions
    test_questions = [
        "How many $2 bn movies were released before 2000?",
        "Which is the earliest film that grossed over $1.5 bn?", 
        "What's the correlation between Rank and Peak?",
        "Draw a scatterplot of Rank and Peak along with a dotted red regression line"
    ]
    
    try:
        results = scraper.process_wikipedia_movies_analysis(test_questions)
        
        print("Wikipedia Movies Analysis Results:")
        for i, result in enumerate(results, 1):
            if isinstance(result, str) and result.startswith("data:image"):
                print(f"{i}. Generated visualization (base64 encoded)")
            else:
                print(f"{i}. {result}")
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
