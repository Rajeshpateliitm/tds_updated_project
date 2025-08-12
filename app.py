"""
Unified FastAPI Application for Data Analyst Agent
Single endpoint that intelligently routes to appropriate modules
"""

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Union
import pandas as pd
import numpy as np
import json
from datetime import datetime, date
def convert_datetime(obj):
    """Recursively convert datetime/date objects in dicts/lists to ISO strings."""
    if isinstance(obj, dict):
        return {k: convert_datetime(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_datetime(v) for v in obj]
    elif isinstance(obj, (datetime, date)):
        return obj.isoformat()
    else:
        return obj
import logging
import tempfile
import os
import re
from pathlib import Path
from datetime import datetime
import asyncio
from io import StringIO, BytesIO
import uuid
from dotenv import load_dotenv
import uvicorn

# Load environment variables
load_dotenv()

# Custom JSON encoder for NumPy types
class NumpyEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        elif isinstance(obj, np.floating):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, pd.Timestamp):
            return obj.isoformat()
        elif isinstance(obj, datetime):
            return obj.isoformat()
        return super(NumpyEncoder, self).default(obj)

# Import our modules
from central_llm_orchestrator import LLMOrchestrator, AnalysisRequest
from csv_analysis_module import CSVAnalysisModule
from web_scraping_module import WebScrapingModule
from database_module import DatabaseModule

# Configure logging
log_level = os.getenv('LOG_LEVEL', 'INFO').upper()
logging.basicConfig(level=getattr(logging, log_level))
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="🤖 Data Analyst Agent API",
    description="""
    ## Advanced AI-Powered Data Analysis Platform
    
    A unified API endpoint that intelligently analyzes your data and questions to provide instant insights.
    
    ### 🎯 Single Endpoint Design:
    - **`POST /api`** - Universal analysis endpoint
    - Automatically detects data type and routes to appropriate module
    - Returns answers as a simple list format
    
    ### 📊 Supported Data Sources:
    - **CSV/Excel Files** - Business data analysis
    - **Text Questions** - Web scraping and database queries
    - **Mixed Input** - Questions + data files
    
    ### 🚀 Features:
    - **AI-Powered Routing** - Gemini Flash determines which module to use
    - **Business Intelligence** - Sales, Customer, Financial, HR analysis
    - **Web Scraping** - Wikipedia and website data extraction
    - **Database Queries** - DuckDB and S3 Parquet file analysis
    - **Visualizations** - Charts and graphs with base64 encoding
    
    ### 📋 Response Format:
    Simple list of answers: `["answer1", "answer2", "answer3"]`
    """,
    version=os.getenv('APP_VERSION', '1.0.0'),
    docs_url="/docs",
    redoc_url="/redoc",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize orchestrator with API key from environment
orchestrator = LLMOrchestrator()

# Setup Gemini API key from environment
gemini_api_key = os.getenv('GEMINI_API_KEY')
if gemini_api_key:
    orchestrator.setup_gemini_api(gemini_api_key)
    logger.info("✓ Gemini API configured from environment")
else:
    logger.warning("⚠ GEMINI_API_KEY not found in environment - AI features will be limited")

# Pydantic models
class HealthResponse(BaseModel):
    status: str = Field(..., description="Service health status")
    timestamp: datetime = Field(..., description="Current server timestamp")
    version: str = Field(..., description="API version")
    modules_loaded: Dict[str, bool] = Field(..., description="Status of analysis modules")

class ApiResponse(BaseModel):
    answers: List[Any] = Field(..., description="List of answers to the questions")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata about the analysis")
    
    class Config:
        json_encoders = {
            np.integer: lambda v: int(v),
            np.floating: lambda v: float(v),
            np.ndarray: lambda v: v.tolist(),
        }

class ErrorResponse(BaseModel):
    error: str = Field(..., description="Error message")
    timestamp: datetime = Field(default_factory=datetime.now, description="Error timestamp")

@app.get("/", 
         summary="Root endpoint", 
         description="Welcome message and API overview")
async def root():
    """Root endpoint providing API overview."""
    return {
        "message": "🤖 Data Analyst Agent API",
        "description": "Universal data analysis platform with single endpoint design",
        "version": os.getenv('APP_VERSION', '1.0.0'),
        "main_endpoint": "/api",
        "documentation": "/docs",
        "health_check": "/health",
        "features": [
            "Single unified endpoint",
            "Intelligent module routing", 
            "CSV/Excel analysis",
            "Web scraping",
            "Database queries",
            "AI-enhanced insights"
        ]
    }

@app.get("/health", 
         response_model=HealthResponse,
         summary="Health check endpoint",
         description="Check API health and module status")
async def health_check():
    """Health check endpoint."""
    try:
        modules_status = {
            "web_scraping_module": hasattr(orchestrator, 'web_scraping_module'),
            "database_module": hasattr(orchestrator, 'database_module'),
            "csv_analysis_module": hasattr(orchestrator, 'csv_analysis_module'),
            "gemini_api_configured": orchestrator.gemini_api_key is not None
        }
        
        return HealthResponse(
            status="healthy",
            timestamp=datetime.now(),
            version=os.getenv('APP_VERSION', '1.0.0'),
            modules_loaded=modules_status
        )
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")

@app.post("/analyze", 
          summary="Universal Data Analysis", 
          description="Analyze questions with optional data files using appropriate modules",
          response_model=None,  # Allow flexible response format
          responses={
              200: {"description": "Analysis results", 
                   "content": {"application/json": {"example": [1, "Titanic", 0.485782, "data:image/..."]}}}
          })
async def analyze_data(
    questions: Optional[str] = Form(None, description="Analysis questions (one per line or comma-separated)"),
    questions_file: Optional[UploadFile] = File(None, description="Text file containing questions"),
    data_file: Optional[UploadFile] = File(None, description="CSV/Excel file for analysis"),
    include_metadata: Optional[bool] = Form(False, description="Include analysis metadata in response")
):
    """
    Universal data analysis endpoint that:
    1. Accepts questions as text or file
    2. Accepts optional data files (CSV/Excel)
    3. Automatically determines which module to use
    4. Returns answers as a simple list
    
    **Input Scenarios:**
    - Text questions only → Web scraping or database analysis
    - Questions + CSV file → CSV business analysis
    - Questions file only → Based on content analysis
    - Questions file + CSV → Comprehensive analysis
    
    **Response Format:**
    ```json
    {
        "answers": ["answer1", "answer2", "answer3"],
        "metadata": {...} // Optional
    }
    ```
    """
    try:
        start_time = datetime.now()
        
        # Step 1: Extract questions from input and detect format
        question_list = []
        is_structured_request = False
        
        if questions:
            # Parse questions from form field
            if '\n' in questions:
                question_list = [q.strip() for q in questions.split('\n') if q.strip()]
            elif ',' in questions:
                question_list = [q.strip() for q in questions.split(',') if q.strip()]
            else:
                question_list = [questions.strip()]
        
        if questions_file:
            # Read questions from uploaded file
            try:
                questions_content = await questions_file.read()
                questions_text = questions_content.decode('utf-8')
                
                # Check if this is a structured JSON request
                is_structured_request = detect_json_format_request(questions_text)
                
                if is_structured_request:
                    # Handle as a single structured request
                    logger.info("Detected structured JSON format request")
                    question_list = [questions_text.strip()]  # Pass entire content as one question
                elif any(keyword in questions_text.lower() for keyword in ['duckdb', 'sql', 'select', 'from', 'where', 'install httpfs']):
                    # Handle as database/SQL analysis request
                    logger.info("Detected database/SQL analysis request")
                    question_list = [questions_text.strip()]  # Pass entire content as one question
                else:
                    # Extract individual questions (existing logic)
                    raw_lines = [q.strip() for q in questions_text.split('\n') if q.strip()]
                    file_questions = []
                    current_question = ""
                    
                    for line in raw_lines:
                        # Skip instruction lines, URLs, and non-question content
                        if any(skip_word in line.lower() for skip_word in [
                            'scrape the list', 'wikipedia', 'url:', 'http', 'answer the following',
                            'respond with', 'json array', 'return as a base', 'data uri', 'string',
                            'base-64 encoded', 'under 100,000 bytes', 'iVBORw0KG'
                        ]):
                            continue
                        
                        # Check if this is a numbered question start
                        if re.match(r'^\d+\.', line):
                            # Save previous question if exists
                            if current_question.strip():
                                file_questions.append(current_question.strip())
                            # Start new question (remove number prefix)
                            current_question = re.sub(r'^\d+\.\s*', '', line)
                        else:
                            # This might be a continuation of the previous question
                            if current_question and len(line) > 10:  # Only append substantial continuations
                                current_question += " " + line
                    
                    # Don't forget the last question
                    if current_question.strip():
                        file_questions.append(current_question.strip())
                    
                    # Additional filtering for valid questions only
                    final_questions = []
                    for q in file_questions:
                        if len(q) > 10 and (q.endswith('?') or 'draw' in q.lower() or 'plot' in q.lower()):
                            final_questions.append(q)
                    
                    question_list.extend(final_questions)
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Error reading questions file: {str(e)}")
        
        if not question_list:
            raise HTTPException(status_code=400, detail="No questions provided. Please provide questions via 'questions' field or 'questions_file'.")
        
        logger.info(f"Received {len(question_list)} questions for analysis:")
        for i, q in enumerate(question_list, 1):
            logger.info(f"  {i}. {q}")
        
        # Step 2: Handle data file if provided
        csv_data = None
        temp_csv_path = None
        
        if data_file:
            try:
                # Validate file type
                if not data_file.filename.lower().endswith(('.csv', '.xlsx', '.xls')):
                    raise HTTPException(status_code=400, detail="Data file must be CSV or Excel format")
                
                # Save temporary file
                temp_csv_path = f"temp_{uuid.uuid4()}_{data_file.filename}"
                with open(temp_csv_path, "wb") as temp_file:
                    content = await data_file.read()
                    temp_file.write(content)
                
                # Load CSV data
                if data_file.filename.lower().endswith('.csv'):
                    csv_data = pd.read_csv(temp_csv_path)
                else:
                    csv_data = pd.read_excel(temp_csv_path)
                
                logger.info(f"Loaded data file with shape: {csv_data.shape}")
                
            except Exception as e:
                if temp_csv_path and os.path.exists(temp_csv_path):
                    os.remove(temp_csv_path)
                raise HTTPException(status_code=400, detail=f"Error processing data file: {str(e)}")
        
        # Step 3: Intelligent module routing
        try:
            # Create analysis request
            analysis_requests = orchestrator.determine_module_and_parse_questions(question_list)
            
            if not analysis_requests:
                # Fallback: determine based on data presence
                if csv_data is not None:
                    analysis_requests = [AnalysisRequest(
                        questions=question_list,
                        module_type='csv',
                        csv_data=csv_data
                    )]
                else:
                    analysis_requests = [AnalysisRequest(
                        questions=question_list,
                        module_type='web_scraping'
                    )]
            
            # Add CSV data to requests if available
            if csv_data is not None:
                for request in analysis_requests:
                    if request.module_type == 'csv' or 'csv' in ' '.join(question_list).lower():
                        request.csv_data = csv_data
                        request.module_type = 'csv'
            
        except Exception as e:
            logger.warning(f"AI routing failed: {str(e)}. Using fallback routing.")
            # Fallback routing
            if csv_data is not None:
                analysis_requests = [AnalysisRequest(
                    questions=question_list,
                    module_type='csv',
                    csv_data=csv_data
                )]
            else:
                analysis_requests = [AnalysisRequest(
                    questions=question_list,
                    module_type='web_scraping'
                )]
        
        # Step 4: Execute analysis
        all_answers = []
        metadata = {
            "modules_used": [],
            "questions_count": len(question_list),
            "processing_time_seconds": 0,
            "analysis_timestamp": start_time.isoformat()
        }
        
        for request in analysis_requests:
            try:
                logger.info(f"Executing analysis with module: {request.module_type}")
                results = orchestrator.execute_analysis(request)
                
                logger.info(f"MAIN DEBUG: Raw results from orchestrator: {results}")
                logger.info(f"MAIN DEBUG: Results type: {type(results)}")
                
                # Extract answers from results
                logger.info(f"MAIN DEBUG: Calling extract_answers_from_results with is_structured_request={is_structured_request}")
                answers = extract_answers_from_results(results, question_list, is_structured_request)
                logger.info(f"MAIN DEBUG: extract_answers_from_results returned: {answers}")
                logger.info(f"MAIN DEBUG: Returned answers type: {type(answers)}")
                
                # Handle structured vs list answers differently
                logger.info(f"MAIN DEBUG: is_structured_request={is_structured_request}, isinstance(answers, dict)={isinstance(answers, dict)}")
                if is_structured_request and isinstance(answers, dict):
                    # For structured requests, use the dictionary directly and break
                    all_answers = [answers]
                    logger.info(f"MAIN DEBUG: Set all_answers to structured dictionary and breaking loop")
                    break
                elif isinstance(answers, dict):
                    # For non-structured requests, also use the dictionary directly and break
                    all_answers = [answers]
                    logger.info(f"MAIN DEBUG: Set all_answers to dictionary and breaking loop")
                    break
                else:
                    # For list answers, extend as usual
                    all_answers.extend(answers)
                    logger.info(f"MAIN DEBUG: Extended list answers to all_answers")
                
                metadata["modules_used"].append(request.module_type)
                
            except Exception as e:
                logger.error(f"Analysis execution failed: {str(e)}")
                # Add error as answer
                all_answers.append(f"Error analyzing question: {str(e)}")
        
        # Step 5: Clean up temporary files
        if temp_csv_path and os.path.exists(temp_csv_path):
            os.remove(temp_csv_path)
        
        # Step 6: Calculate processing time
        end_time = datetime.now()
        metadata["processing_time_seconds"] = (end_time - start_time).total_seconds()
        
        # Step 7: Prepare response with JSON-safe data
        # Handle structured vs. list responses
        logger.info(f"all_answers: {all_answers}")
        logger.info(f"all_answers length: {len(all_answers)}")
        logger.info(f"all_answers types: {[type(ans) for ans in all_answers]}")
        
        # Always return the dictionary directly for structured requests
        if is_structured_request and len(all_answers) == 1 and isinstance(all_answers[0], dict):
            response_data = all_answers[0]
            logger.info(f"Structured response: {response_data}")
        elif len(all_answers) == 1 and isinstance(all_answers[0], dict):
            response_data = all_answers[0]
            logger.info(f"Structured response: {response_data}")
        else:
            logger.info(f"Taking list response path: is_structured_request={is_structured_request}, len={len(all_answers)}, first_type={type(all_answers[0]) if all_answers else 'empty'}")
            # Ensure all answers are JSON serializable for list responses
            json_safe_answers = []
            for answer in all_answers:
                if isinstance(answer, (np.integer, np.int32, np.int64)):
                    json_safe_answers.append(int(answer))
                elif isinstance(answer, (np.floating, np.float32, np.float64)):
                    json_safe_answers.append(float(answer))
                elif isinstance(answer, np.ndarray):
                    json_safe_answers.append(answer.tolist())
                else:
                    json_safe_answers.append(answer)
            # Return format based on whether metadata is requested
            if include_metadata:
                response_data = {"answers": json_safe_answers, "metadata": metadata}
            else:
                response_data = json_safe_answers
        
        logger.info(f"Analysis completed. Returning response of type: {type(response_data)}")
        
        # Convert datetime objects before returning JSONResponse
        safe_response_data = convert_datetime(response_data)
        return JSONResponse(
            content=safe_response_data,
            status_code=200,
            headers={"Content-Type": "application/json"}
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

def extract_answers_from_results(results: Any, questions: List[str], is_structured_request: bool = False) -> List[Any]:
    """
    Extract answers from complex analysis results, preserving original types
    
    Args:
        results: Analysis results from modules (can be dict, list, or other)
        questions: Original questions
        is_structured_request: Whether this is asking for a structured JSON response
        
    Returns:
        List of answers preserving original types (int, float, str, etc.)
    """
    try:
        logger.info(f"Processing results of type: {type(results)}")
        logger.info(f"Results content: {results}")
        logger.info(f"Number of questions: {len(questions)}")
        logger.info(f"Is structured request: {is_structured_request}")
        
        if isinstance(results, list):
            logger.info(f"Processing list results with {len(results)} items")
            
            # Look for the actual answer (first non-string item that's not metadata)
            for i, item in enumerate(results):
                logger.info(f"Examining item {i}: {item} (type: {type(item)})")
                
                # Skip module metadata strings
                if isinstance(item, str) and item in ['web_scraping', 'fallback_wikipedia', 'csv_analysis', 'database']:
                    logger.info(f"Skipping metadata: {item}")
                    continue
                
                # Found the actual answer
                if isinstance(item, list):
                    # This list IS the answer
                    logger.info(f"Found complete answer list: {item}")
                    if is_structured_request and len(item) == 1 and isinstance(item[0], dict):
                        # For structured requests, return the dictionary directly
                        return item[0]
                    return item  # Return as-is without any processing
                elif isinstance(item, dict):
                    # Dictionary result - for structured requests, this might be the answer
                    logger.info(f"Found dictionary answer: {item}")
                    if is_structured_request:
                        return item  # Return the structured object directly
                    else:
                        return [item]  # Wrap in list for normal requests
                else:
                    # Single item answer
                    logger.info(f"Found single answer: {item}")
                    return [item]  # Wrap single item in list
            
            # Fallback - return all non-metadata items
            return [item for item in results if not (isinstance(item, str) and item in ['web_scraping', 'fallback_wikipedia', 'csv_analysis', 'database'])]
                
        elif isinstance(results, dict):
            # Handle dictionary results
            logger.info(f"Processing dictionary with keys: {results.keys()}")
            # If it's a metadata dict, fallback to previous logic
            if any(key in results for key in ['module', 'type', 'metadata']):
                logger.info(f"EXTRACTION DEBUG: Metadata dict detected, falling through to fallback logic.")
                answers = []
                for key, value in results.items():
                    if key not in ['module', 'type', 'metadata']:
                        logger.info(f"EXTRACTION DEBUG: Adding value for key {key}: {value} (type: {type(value)})")
                        answers.append(value)
                logger.info(f"EXTRACTION DEBUG: Fallback returning answers: {answers}")
                return answers
            # Otherwise, return the dict as-is (preserve question-to-answer mapping)
            logger.info(f"EXTRACTION DEBUG: Returning dictionary directly: {results}")
            return results
        else:
            # Single result
            return [results]
            
    except Exception as e:
        logger.error(f"Error extracting answers: {str(e)}")
        return [f"Error processing results: {str(e)}"]

def detect_json_format_request(questions_text: str) -> bool:
    """
    Detect if the questions text is asking for a structured JSON response
    
    Args:
        questions_text: The full text from the questions file
        
    Returns:
        bool: True if this appears to be a JSON format request
    """
    text_lower = questions_text.lower()
    
    # Strong indicators of JSON format request
    json_indicators = [
        'return a json object',
        'return json object',
        'json object with keys',
        'return a json',
        'return json',
        'json response',
        'json format'
    ]
    
    # Check for JSON structure patterns
    has_json_structure = (
        '- `' in questions_text and '`: ' in questions_text  # Markdown key format like `total_sales`: number
        or '"' in questions_text and '":' in questions_text  # JSON key format like "total_sales": number  
    )
    
    # Check for key-value specifications
    has_key_specs = bool(re.search(r'[`"][\w_]+[`"]:\s*(string|number|boolean|array|object)', questions_text, re.IGNORECASE))
    
    return (
        any(indicator in text_lower for indicator in json_indicators) or
        (has_json_structure and has_key_specs)
    )

def format_single_result(item: Any) -> Any:
    """Format a single result item, ensuring NumPy types are converted to Python types"""
    import numpy as np
    
    if isinstance(item, str):
        return item  # Keep strings as-is (including base64 images)
    elif isinstance(item, np.integer):
        return int(item)  # Convert to Python int
    elif isinstance(item, np.floating):
        return float(item)  # Convert to Python float
    elif isinstance(item, np.ndarray):
        return item.tolist()  # Convert arrays to lists
    elif isinstance(item, (int, float)):
        return item  # Already Python types
    elif isinstance(item, dict):
        return item  # Return dict as-is for JSON response
    elif isinstance(item, list):
        return item  # Return list as-is
    else:
        return item  # Return other types as-is

def format_module_results(results: Dict[str, Any]) -> List[Any]:
    """Format module-specific dictionary results into answers"""
    answers = []
    
    for key, value in results.items():
        formatted_value = format_single_result(value)
        answers.append(formatted_value)
    
    return answers

# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    # Convert datetime objects in error response
    safe_error = convert_datetime(ErrorResponse(error=exc.detail).dict())
    return JSONResponse(
        status_code=exc.status_code,
        content=safe_error
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {str(exc)}")
    safe_error = convert_datetime(ErrorResponse(error="Internal server error occurred").dict())
    return JSONResponse(
        status_code=500,
        content=safe_error
    )

def main():
    """Main function to run the FastAPI server"""
    host = os.getenv('HOST', 'localhost')
    port = int(os.getenv('PORT', '8000'))
    debug_mode = os.getenv('DEBUG', 'False').lower() == 'true'
    
    print("🤖 Starting Data Analyst Agent API Server")
    print("=" * 50)
    print(f"📊 Single Endpoint Design: POST /api")
    print(f"📖 Documentation: http://{host}:{port}/docs")
    print(f"🔍 API Explorer: http://{host}:{port}/redoc")
    print("=" * 50)
    
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=port,
        reload=debug_mode,
        log_level=log_level.lower()
    )

if __name__ == "__main__":
    main()
