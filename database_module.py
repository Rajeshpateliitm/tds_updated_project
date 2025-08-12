import numpy as np
import pandas as pd
import logging
import re
import base64
from io import BytesIO
from typing import List, Dict, Any, Tuple
from scipy import stats
import matplotlib.pyplot as plt

import numpy as np
import pandas as pd
import logging
import re
import base64
from io import BytesIO
from typing import List, Dict, Any, Tuple
from scipy import stats
import matplotlib.pyplot as plt

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

class DatabaseModule:
    def process_database_analysis(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        if 'questions' in parameters:
            questions = parameters['questions']
        else:
            years = parameters.get('years', [2019, 2020, 2021, 2022])
            year_start = min(years)
            year_end = max(years)
            court_code = parameters.get('court_code', '33_10')
            questions = [
                {
                    'question': f"Which high court disposed the most cases from {year_start} - {year_end}?",
                    'query': f"SELECT court, COUNT(*) AS case_count FROM read_parquet('s3://indian-high-court-judgments/metadata/parquet/year=*/court=*/bench=*/metadata.parquet?s3_region={parameters.get('s3_region', 'ap-south-1')}') WHERE year BETWEEN {year_start} AND {year_end} GROUP BY court ORDER BY case_count DESC LIMIT 1"
                },
                {
                    'question': f"What's the regression slope of the date_of_registration - decision_date by year in the court={court_code}?",
                    'query': f"WITH DateDiffs AS (SELECT julian(decision_date) - julian(date_of_registration) AS days_diff, year FROM read_parquet('s3://indian-high-court-judgments/metadata/parquet/year=*/court=*/bench=*/metadata.parquet?s3_region={parameters.get('s3_region', 'ap-south-1')}') WHERE court = '{court_code}' AND decision_date IS NOT NULL AND date_of_registration IS NOT NULL) SELECT a, b FROM (SELECT SUM(days_diff * year) / SUM(year * year) - AVG(days_diff) * SUM(year) / SUM(year * year) AS a, SUM(days_diff * year) / SUM(year * year) - AVG(days_diff) * SUM(year) / SUM(year * year) AS b FROM DateDiffs)"
                },
                {
                    'question': f"Plot the year and # of days of delay from the above question as a scatterplot with a regression line. Encode as a base64 data URI under 100,000 characters",
                    'query': "This requires a visualization library (e.g., matplotlib, seaborn) and not directly possible within a DuckDB query. The data needs to be extracted from the database using the previous query and then plotted in a suitable environment."
                }
            ]
        return self.process_indian_court_analysis(questions)
    def process_indian_court_analysis(self, questions: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Main processing function for Indian court database analysis
        Args:
            questions: List of question dicts with 'question' and 'query' keys
        Returns:
            Dictionary mapping question text to answer
        """
        import duckdb
        answers = {}
        previous_df = None
        if not hasattr(self, 'conn') or self.conn is None:
            self.conn = duckdb.connect(database=':memory:')
        for idx, q in enumerate(questions):
            if not isinstance(q, dict):
                answers[f"Question {idx}"] = f"Error: Question item is not a dict, got {type(q)}"
                continue
            question_text = q.get('question')
            query_text = q.get('query')
            if not query_text:
                answers[question_text] = "No query provided."
                continue
            try:
                # Plot question uses previous_df
                if 'plot' in question_text.lower() and 'scatterplot' in question_text.lower():
                    if previous_df is not None and 'year' in previous_df.columns and ('days_diff' in previous_df.columns or 'delay_days' in previous_df.columns):
                        y_col = 'days_diff' if 'days_diff' in previous_df.columns else 'delay_days'
                        import matplotlib.pyplot as plt
                        from io import BytesIO
                        import base64
                        plt.figure(figsize=(8,5))
                        plt.scatter(previous_df['year'], previous_df[y_col], alpha=0.7)
                        z = np.polyfit(previous_df['year'], previous_df[y_col], 1)
                        p = np.poly1d(z)
                        plt.plot(previous_df['year'], p(previous_df['year']), "r--")
                        plt.xlabel('Year')
                        plt.ylabel('Days of Delay')
                        plt.title('Year vs Days of Delay')
                        buf = BytesIO()
                        plt.tight_layout()
                        plt.savefig(buf, format='webp')
                        plt.close()
                        buf.seek(0)
                        img_base64 = base64.b64encode(buf.read()).decode('utf-8')
                        answers[question_text] = f"data:image/webp;base64,{img_base64}"
                    else:
                        answers[question_text] = "Plot error: Required columns ('year', 'days_diff' or 'delay_days') not found."
                    continue
                # Fix regression query: replace %J with julian and ensure year column
                if "%J" in query_text:
                    query_text = re.sub(r"STRFTIME\('%J', ([^)]+)\)", r"julian(\1)", query_text)
                query_text = re.sub(r"JULIANDAY", "julian", query_text, flags=re.IGNORECASE)
                # Execute query
                if query_text.strip().lower().startswith("select") or "with" in query_text.strip().lower():
                    result = self.conn.execute(query_text).fetchdf()
                    # For regression slope, extract value
                    if 'regression slope' in question_text.lower():
                        slope = None
                        for col in result.columns:
                            if "slope" in col.lower() or "a" in col.lower():
                                slope = result[col].iloc[0]
                        answers[question_text] = slope if slope is not None else result.to_dict()
                    # For case count, extract top court
                    elif 'disposed the most cases' in question_text.lower():
                        if 'court' in result.columns and 'case_count' in result.columns:
                            answers[question_text] = result.iloc[0].to_dict()
                        else:
                            answers[question_text] = result.to_dict()
                    else:
                        answers[question_text] = result.to_dict()
                    previous_df = result
                else:
                    answers[question_text] = "Query not executed (not a SELECT/CTE)."
            except Exception as e:
                answers[question_text] = f"Query error: {str(e)}"
        return answers
