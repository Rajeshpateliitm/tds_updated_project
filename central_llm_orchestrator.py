"""
Central LLM Orchestrator for Data Analyst Agent
Integrates with Gemini Flash and coordinates all analysis modules
"""

import json
import logging
import re
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import pandas as pd
from dataclasses import dataclass
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

# Import our analysis modules
from web_scraping_module import WebScrapingModule
from database_module import DatabaseModule
from csv_analysis_module import CSVAnalysisModule

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class AnalysisRequest:
    """Data structure for analysis requests"""
    questions: List[str]
    module_type: str
    data_source: Optional[str] = None
    csv_data: Optional[pd.DataFrame] = None
    additional_params: Dict[str, Any] = None

class LLMOrchestrator:
    """
    Central orchestrator that manages API keys, interprets questions,
    and coordinates between different analysis modules
    """
    
    def __init__(self):
        self.gemini_api_key = None
        self.genai_model = None
        self.web_scraping_module = WebScrapingModule()
        self.database_module = DatabaseModule()
        self.csv_analysis_module = CSVAnalysisModule()
        
        # Keywords for module routing
        self.module_keywords = {
            'web_scraping': [
                'wikipedia', 'web scraping', 'scrape', 'website', 'url', 'html',
                'movie', 'film', 'highest-grossing', 'box office', 'billion dollar'
            ],
            'database': [
                'database', 'sql', 'query', 'duckdb', 's3', 'parquet',
                'court', 'indian court', 'case', 'legal', 'judgment'
            ],
            'csv': [
                'csv', 'excel', 'spreadsheet', 'upload', 'file analysis',
                'sales', 'customer', 'financial', 'business data'
            ]
        }
    
    def setup_gemini_api(self, api_key: str) -> bool:
        """
        Configure Gemini API with the provided key
        
        Args:
            api_key: Gemini API key
            
        Returns:
            True if setup successful, False otherwise
        """
        try:
            self.gemini_api_key = api_key
            genai.configure(api_key=api_key)
            
            # Initialize the model with safety settings
            self.genai_model = genai.GenerativeModel(
                'gemini-1.5-flash',
                safety_settings={
                    HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
                    HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
                }
            )
            
            # Test the API
            test_response = self.genai_model.generate_content("Hello, this is a test.")
            logger.info("Gemini API configured successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to setup Gemini API: {str(e)}")
            return False
    
    def load_questions_from_file(self, questions_file_path: str) -> List[str]:
        """
        Load questions from questions.txt file
        
        Args:
            questions_file_path: Path to questions.txt file
            
        Returns:
            List of questions
        """
        try:
            with open(questions_file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            
            # Split by lines and filter empty lines
            questions = [q.strip() for q in content.split('\n') if q.strip()]
            
            logger.info(f"Loaded {len(questions)} questions from file")
            return questions
            
        except Exception as e:
            logger.error(f"Error loading questions file: {str(e)}")
            return []
    
    def determine_module_and_parse_questions(self, questions: List[str]) -> List[AnalysisRequest]:
        """
        Use Gemini to determine which module to use and parse questions
        
        Args:
            questions: List of questions
            
        Returns:
            List of AnalysisRequest objects
        """
        try:
            analysis_requests = []
            
            for question_batch in self._batch_questions(questions):
                # Create prompt for Gemini
                prompt = self._create_module_detection_prompt(question_batch)
                
                # Get Gemini response
                response = self.genai_model.generate_content(prompt)
                response_text = response.text
                
                logger.info(f"Gemini module detection response: {response_text}")
                
                # Parse Gemini response
                request = self._parse_gemini_response(response_text, question_batch)
                if request:
                    analysis_requests.append(request)
            
            return analysis_requests
            
        except Exception as e:
            logger.error(f"Error in module determination: {str(e)}")
            # Fallback to keyword-based detection
            return self._fallback_module_detection(questions)
    
    def _create_module_detection_prompt(self, questions: List[str]) -> str:
        """Create prompt for Gemini to detect module and extract parameters"""
        questions_text = '\n'.join([f"{i+1}. {q}" for i, q in enumerate(questions)])
        
        prompt = f"""
You are a Data Analysis Router. Analyze the following questions and determine:
1. Which analysis module to use: 'web_scraping', 'database', or 'csv'
2. Extract any specific parameters or data sources mentioned

Questions:
{questions_text}

        Available modules:
        - web_scraping: For ANY website scraping (Wikipedia, news sites, data portals), movie analysis, table extraction
        - database: For DuckDB queries, S3 Parquet files, Indian court data analysis
        - csv: For uploaded CSV/Excel files, business data analysisResponse format (JSON):
{{
    "module": "module_name",
    "data_source": "specific_source_if_mentioned",
    "parameters": {{"key": "value"}},
    "reasoning": "brief explanation"
}}
"""
        return prompt
    
    def _parse_gemini_response(self, response_text: str, questions: List[str]) -> Optional[AnalysisRequest]:
        """Parse Gemini's response to create AnalysisRequest"""
        try:
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                response_json = json.loads(json_match.group())
                
                module_type = response_json.get('module', 'csv')
                data_source = response_json.get('data_source')
                parameters = response_json.get('parameters', {})
                
                return AnalysisRequest(
                    questions=questions,
                    module_type=module_type,
                    data_source=data_source,
                    additional_params=parameters
                )
        
        except Exception as e:
            logger.warning(f"Could not parse Gemini response: {str(e)}")
        
        return None
    
    def _fallback_module_detection(self, questions: List[str]) -> List[AnalysisRequest]:
        """Fallback method using keyword matching"""
        try:
            combined_text = ' '.join(questions).lower()
            
            # Score each module based on keyword matches
            scores = {}
            for module, keywords in self.module_keywords.items():
                score = sum(1 for keyword in keywords if keyword in combined_text)
                scores[module] = score
            
            # Select module with highest score
            best_module = max(scores, key=scores.get) if max(scores.values()) > 0 else 'csv'
            
            logger.info(f"Fallback detection selected module: {best_module}")
            
            return [AnalysisRequest(
                questions=questions,
                module_type=best_module
            )]
            
        except Exception as e:
            logger.error(f"Error in fallback detection: {str(e)}")
            return []
    
    def _batch_questions(self, questions: List[str], batch_size: int = 10) -> List[List[str]]:
        """Split questions into batches for processing"""
        return [questions[i:i + batch_size] for i in range(0, len(questions), batch_size)]
    
    def execute_analysis(self, request: AnalysisRequest) -> Dict[str, Any]:
        """
        Execute analysis based on the request
        
        Args:
            request: AnalysisRequest object
            
        Returns:
            Analysis results
        """
        try:
            logger.info(f"Executing analysis with module: {request.module_type}")
            
            if request.module_type == 'web_scraping':
                return self._execute_web_scraping_analysis(request)
            elif request.module_type == 'database':
                return self._execute_database_analysis(request)
            elif request.module_type == 'csv':
                return self._execute_csv_analysis(request)
            else:
                raise ValueError(f"Unknown module type: {request.module_type}")
                
        except Exception as e:
            logger.error(f"Error executing analysis: {str(e)}")
            return {"error": str(e)}
    
    def _execute_web_scraping_analysis(self, request: AnalysisRequest) -> Dict[str, Any]:
        """Execute web scraping analysis for ANY website"""
        try:
            questions_text = ' '.join(request.questions).lower()
            
            # Check if it's Wikipedia movies (use specialized analysis)
            if 'wikipedia.org' in questions_text and any(keyword in questions_text for keyword in ['movie', 'film', 'highest-grossing']):
                results = self.web_scraping_module.process_wikipedia_movies_analysis(request.questions)
                return {
                    "results": results,
                    "module": "web_scraping", 
                    "type": "wikipedia_movies"
                }
            
            # For any other website (news, data portals, general sites)
            elif any(url_pattern in questions_text for url_pattern in ['http://', 'https://', '.com', '.org', '.net']):
                results = self.web_scraping_module.process_general_website_analysis(request.questions)
                return {
                    "results": results,
                    "module": "web_scraping",
                    "type": "general_website"
                }
            
            # Fallback: assume Wikipedia if no explicit URL
            else:
                results = self.web_scraping_module.process_wikipedia_movies_analysis(request.questions)
                return {
                    "results": results,
                    "module": "web_scraping",
                    "type": "fallback_wikipedia"
                }
            
        except Exception as e:
            logger.error(f"Error in web scraping analysis: {str(e)}")
            return {"error": str(e)}
    
    def _execute_database_analysis(self, request: AnalysisRequest) -> Dict[str, Any]:
        """Execute database analysis"""
        try:
            # Check if questions are about Indian court data
            court_keywords = ['court', 'case', 'legal', 'judgment', 'indian']
            is_court_data = any(keyword in ' '.join(request.questions).lower() 
                              for keyword in court_keywords)
            
            if is_court_data:
                # Execute database queries
                return self.database_module.process_database_analysis(request.questions)
            
            # For other database requests
            return {
                "message": "Database analysis ready",
                "questions_received": len(request.questions),
                "module": "database"
            }
            
        except Exception as e:
            logger.error(f"Error in database analysis: {str(e)}")
            return {"error": str(e)}
    
    def _execute_csv_analysis(self, request: AnalysisRequest) -> Dict[str, Any]:
        """Execute CSV analysis"""
        try:
            # If CSV data is provided
            if request.csv_data is not None:
                results = self.csv_analysis_module.process_csv_analysis(
                    request.csv_data, request.questions
                )
                
                # Wrap results in consistent format like other modules
                return {
                    "results": results,
                    "module": "csv_analysis",
                    "type": "business_analysis"
                }
            
            # If CSV file path is provided
            if request.data_source and Path(request.data_source).exists():
                csv_data = self.csv_analysis_module.load_and_validate_csv(request.data_source)
                results = self.csv_analysis_module.process_csv_analysis(csv_data, request.questions)
                
                # Wrap results in consistent format
                return {
                    "results": results,
                    "module": "csv_analysis", 
                    "type": "business_analysis"
                }
            
            # Return template response if no data provided
            return {
                "message": "CSV analysis ready - please provide CSV file or data",
                "questions_received": len(request.questions),
                "module": "csv"
            }
            
        except Exception as e:
            logger.error(f"Error in CSV analysis: {str(e)}")
            return {"error": str(e)}
    
    def enhance_response_with_gemini(self, raw_results: Dict[str, Any], original_questions: List[str]) -> Dict[str, Any]:
        """
        Use Gemini to enhance and format the final response
        
        Args:
            raw_results: Raw analysis results
            original_questions: Original questions asked
            
        Returns:
            Enhanced response
        """
        try:
            if not self.genai_model:
                return raw_results
            
            # Create enhancement prompt
            prompt = f"""
You are a Data Analysis Assistant. Please format and enhance the following analysis results to be more user-friendly and comprehensive.

Original Questions:
{chr(10).join([f'{i+1}. {q}' for i, q in enumerate(original_questions)])}

Raw Analysis Results:
{json.dumps(raw_results, indent=2)}

Please provide:
1. A clear summary of findings
2. Key insights and patterns discovered
3. Formatted presentation of numerical results
4. Any recommendations based on the data

Keep the response professional and data-driven.
"""
            
            response = self.genai_model.generate_content(prompt)
            
            return {
                "raw_results": raw_results,
                "enhanced_summary": response.text,
                "total_questions_processed": len(original_questions)
            }
            
        except Exception as e:
            logger.warning(f"Could not enhance response with Gemini: {str(e)}")
            return raw_results
    
    def process_complete_analysis(self, questions_file_path: str, csv_file_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Complete analysis pipeline from questions file to final results
        
        Args:
            questions_file_path: Path to questions.txt file
            csv_file_path: Optional path to CSV file for analysis
            
        Returns:
            Complete analysis results
        """
        try:
            logger.info("Starting complete analysis pipeline")
            
            # Load questions
            questions = self.load_questions_from_file(questions_file_path)
            if not questions:
                return {"error": "No questions loaded"}
            
            # Determine module and parse questions
            analysis_requests = self.determine_module_and_parse_questions(questions)
            if not analysis_requests:
                return {"error": "Could not determine analysis module"}
            
            # If CSV file is provided, add it to CSV requests
            if csv_file_path and Path(csv_file_path).exists():
                for request in analysis_requests:
                    if request.module_type == 'csv':
                        request.csv_data = self.csv_analysis_module.load_and_validate_csv(csv_file_path)
            
            # Execute all analysis requests
            all_results = {}
            for i, request in enumerate(analysis_requests):
                result = self.execute_analysis(request)
                all_results[f"analysis_{i+1}"] = {
                    "module_used": request.module_type,
                    "questions": request.questions,
                    "results": result
                }
            
            # Enhance with Gemini if available
            if self.genai_model:
                enhanced_results = self.enhance_response_with_gemini(all_results, questions)
                return enhanced_results
            
            return all_results
            
        except Exception as e:
            logger.error(f"Error in complete analysis pipeline: {str(e)}")
            return {"error": str(e)}

def main():
    """
    Main function to demonstrate the LLM Orchestrator
    """
    orchestrator = LLMOrchestrator()
    
    # Example: Setup API key (in real scenario, this would be provided by user)
    print("Data Analyst Agent - LLM Orchestrator")
    print("=" * 50)
    
    # Get API key from user
    api_key = input("Please enter your Gemini API key: ").strip()
    
    if not api_key:
        print("No API key provided. Running in basic mode without Gemini enhancement.")
    else:
        success = orchestrator.setup_gemini_api(api_key)
        if success:
            print("✓ Gemini API configured successfully")
        else:
            print("✗ Failed to configure Gemini API")
    
    # Test with sample questions
    sample_questions = [
        "What is the total revenue of billion-dollar movies by decade?",
        "Show correlation between rank and peak of highest-grossing films",
        "Create a visualization showing top movies by revenue"
    ]
    
    print(f"\nTesting with {len(sample_questions)} sample questions...")
    
    # Create analysis request
    request = AnalysisRequest(
        questions=sample_questions,
        module_type="web_scraping"
    )
    
    # Execute analysis
    results = orchestrator.execute_analysis(request)
    
    print("\nAnalysis Results:")
    print("=" * 30)
    
    if isinstance(results, dict):
        for key, value in results.items():
            if isinstance(value, str) and value.startswith("data:image"):
                print(f"{key}: [Base64 encoded image]")
            elif isinstance(value, (dict, list)):
                print(f"{key}: {json.dumps(value, indent=2)}")
            else:
                print(f"{key}: {value}")
    else:
        print(results)
    
    print("\n" + "=" * 50)
    print("LLM Orchestrator test completed")

if __name__ == "__main__":
    main()
