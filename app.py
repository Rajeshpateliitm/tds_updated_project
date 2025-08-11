"""
FastAPI Application for Data Analyst Agent
Provides REST API endpoints for data analysis with Swagger documentation
"""

from fastapi import FastAPI, File, UploadFile, Form, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional, Union
import pandas as pd
import json
import logging
import tempfile
import os
from pathlib import Path
from datetime import datetime
import asyncio
from io import StringIO, BytesIO
import uuid
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import our modules
from central_llm_orchestrator import LLMOrchestrator
from csv_analysis_module import CSVAnalysisModule
from web_scraping_module import WebScrapingModule
from database_module import DatabaseModule

# Configure logging
log_level = os.getenv('LOG_LEVEL', 'INFO').upper()
logging.basicConfig(level=getattr(logging, log_level))
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Data Analyst Agent API",
    description="""
    ## 🤖 Advanced Data Analyst Agent
    
    This API provides comprehensive data analysis capabilities using AI-powered insights.
    
    ### 🔥 Features:
    - **Web Scraping**: Extract and analyze data from Wikipedia and other websites
    - **Database Queries**: Query large-scale datasets using DuckDB and S3 Parquet files
    - **CSV Analysis**: Upload and analyze business data with automatic domain detection
    - **AI Enhancement**: Powered by Google Gemini Flash for intelligent question interpretation
    - **Visualizations**: Generate charts and plots with base64 encoding
    
    ### 📊 Supported Scenarios:
    - Sales performance analysis
    - Customer analytics and segmentation
    - Financial data analysis
    - HR metrics and reporting
    - Marketing campaign analysis
    - Inventory management insights
    
    ### 🚀 Getting Started:
    1. Set your GEMINI_API_KEY in the .env file
    2. Upload questions via text or file using `/analyze/*` endpoints
    3. Get enhanced AI-powered insights in JSON format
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

# Pydantic models for request/response validation
class HealthResponse(BaseModel):
    status: str = Field(..., description="Service health status")
    timestamp: datetime = Field(..., description="Current server timestamp")
    version: str = Field(..., description="API version")
    modules_loaded: Dict[str, bool] = Field(..., description="Status of analysis modules")

class TextAnalysisRequest(BaseModel):
    questions: List[str] = Field(..., description="List of analysis questions", min_items=1)
    analysis_type: Optional[str] = Field("auto", description="Analysis type: 'web_scraping', 'database', 'csv', or 'auto'")
    data_source: Optional[str] = Field(None, description="Optional data source URL or identifier")

class AnalysisResponse(BaseModel):
    success: bool = Field(..., description="Analysis success status")
    results: Union[Dict[str, Any], List[Any]] = Field(..., description="Analysis results")
    metadata: Dict[str, Any] = Field(..., description="Analysis metadata including module used, processing time, etc.")
    enhanced_summary: Optional[str] = Field(None, description="AI-enhanced summary of findings")

class ErrorResponse(BaseModel):
    success: bool = False
    error: str = Field(..., description="Error message")
    error_code: str = Field(..., description="Error code for debugging")
    timestamp: datetime = Field(default_factory=datetime.now, description="Error timestamp")

# Background task storage
analysis_tasks = {}

@app.get("/", 
         summary="Root endpoint", 
         description="Welcome message and API overview")
async def root():
    """Root endpoint providing API overview and welcome message."""
    return {
        "message": "🤖 Data Analyst Agent API",
        "description": "Advanced AI-powered data analysis platform",
        "version": "1.0.0",
        "documentation": "/docs",
        "health_check": "/health",
        "features": [
            "Web scraping and analysis",
            "Database querying (DuckDB/S3)",
            "CSV/Excel file analysis",
            "AI-enhanced insights",
            "Business intelligence",
            "Data visualizations"
        ]
    }

@app.get("/health", 
         response_model=HealthResponse,
         summary="Health check endpoint",
         description="Check API health and module status")
async def health_check():
    """
    Health check endpoint to verify API status and module availability.
    
    Returns detailed information about:
    - Service health status
    - Module loading status
    - API version
    - Current timestamp
    """
    try:
        # Check module status
        modules_status = {
            "web_scraping_module": hasattr(orchestrator, 'web_scraping_module'),
            "database_module": hasattr(orchestrator, 'database_module'),
            "csv_analysis_module": hasattr(orchestrator, 'csv_analysis_module'),
            "gemini_api_configured": orchestrator.gemini_api_key is not None
        }
        
        return HealthResponse(
            status="healthy",
            timestamp=datetime.now(),
            version="1.0.0",
            modules_loaded=modules_status
        )
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")

@app.post("/analyze/text",
          response_model=AnalysisResponse,
          summary="Analyze data using text questions",
          description="Submit analysis questions as text and get AI-powered insights")
async def analyze_with_text_questions(request: TextAnalysisRequest):
    """
    Analyze data using text-based questions.
    
    This endpoint allows you to:
    - Submit multiple analysis questions
    - Get automatic module routing based on question content
    - Receive AI-enhanced responses with visualizations
    - Support for web scraping, database queries, and general analysis
    
    Example questions:
    - "What are the highest-grossing movies by decade?"
    - "Analyze customer churn rate by demographics"
    - "Show sales performance trends for Q4 2024"
    """
    try:
        start_time = datetime.now()
        
        # Create analysis requests
        analysis_requests = orchestrator.determine_module_and_parse_questions(request.questions)
        
        if not analysis_requests:
            raise HTTPException(status_code=400, detail="Could not determine analysis type for the provided questions")
        
        # Execute analysis
        all_results = {}
        modules_used = []
        
        for i, analysis_request in enumerate(analysis_requests):
            result = orchestrator.execute_analysis(analysis_request)
            modules_used.append(analysis_request.module_type)
            all_results[f"analysis_{i+1}"] = {
                "module_used": analysis_request.module_type,
                "questions": analysis_request.questions,
                "results": result
            }
        
        # Enhance with Gemini if available
        enhanced_summary = None
        if orchestrator.genai_model:
            enhanced_response = orchestrator.enhance_response_with_gemini(all_results, request.questions)
            enhanced_summary = enhanced_response.get("enhanced_summary")
            all_results = enhanced_response.get("raw_results", all_results)
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        return AnalysisResponse(
            success=True,
            results=all_results,
            metadata={
                "modules_used": modules_used,
                "questions_count": len(request.questions),
                "processing_time_seconds": processing_time,
                "analysis_timestamp": datetime.now().isoformat(),
                "ai_enhancement_available": orchestrator.genai_model is not None
            },
            enhanced_summary=enhanced_summary
        )
    
    except Exception as e:
        logger.error(f"Text analysis failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.post("/analyze/file",
          response_model=AnalysisResponse,
          summary="Analyze data using questions file and optional CSV",
          description="Upload questions.txt file and optional CSV for comprehensive analysis")
async def analyze_with_files(
    questions_file: UploadFile = File(..., description="Text file containing analysis questions"),
    csv_file: Optional[UploadFile] = File(None, description="Optional CSV file for data analysis"),
    analysis_type: Optional[str] = Form("auto", description="Analysis type: 'web_scraping', 'database', 'csv', or 'auto'")
):
    """
    Analyze data using uploaded files.
    
    This endpoint supports:
    - **questions.txt**: Text file with one question per line
    - **CSV file**: Optional data file for analysis (Excel files also supported)
    - **Automatic routing**: AI determines the best analysis approach
    - **Multi-format support**: Handles various file encodings and formats
    
    Perfect for batch analysis and comprehensive business intelligence reports.
    """
    try:
        start_time = datetime.now()
        
        # Validate questions file
        if not questions_file.filename.endswith(('.txt', '.text')):
            raise HTTPException(status_code=400, detail="Questions file must be a .txt file")
        
        # Read questions file
        questions_content = await questions_file.read()
        questions_text = questions_content.decode('utf-8')
        questions = [q.strip() for q in questions_text.split('\n') if q.strip()]
        
        if not questions:
            raise HTTPException(status_code=400, detail="No valid questions found in the uploaded file")
        
        # Handle CSV file if provided
        csv_data = None
        csv_temp_path = None
        
        if csv_file:
            if not csv_file.filename.endswith(('.csv', '.xlsx', '.xls')):
                raise HTTPException(status_code=400, detail="Data file must be CSV or Excel format")
            
            # Save CSV to temporary file
            csv_temp_path = f"temp_{uuid.uuid4()}_{csv_file.filename}"
            
            with open(csv_temp_path, "wb") as buffer:
                csv_content = await csv_file.read()
                buffer.write(csv_content)
        
        # Process analysis
        if csv_temp_path:
            results = orchestrator.process_complete_analysis(
                questions_file=None,  # We already have questions
                csv_file_path=csv_temp_path
            )
            
            # Override with our questions
            analysis_requests = orchestrator.determine_module_and_parse_questions(questions)
            if csv_data and analysis_requests:
                for request in analysis_requests:
                    if request.module_type == 'csv':
                        csv_analysis_module = CSVAnalysisModule()
                        csv_data = csv_analysis_module.load_and_validate_csv(csv_temp_path)
                        request.csv_data = csv_data
        else:
            # Text-only analysis
            analysis_requests = orchestrator.determine_module_and_parse_questions(questions)
            
            all_results = {}
            modules_used = []
            
            for i, request in enumerate(analysis_requests):
                result = orchestrator.execute_analysis(request)
                modules_used.append(request.module_type)
                all_results[f"analysis_{i+1}"] = {
                    "module_used": request.module_type,
                    "questions": request.questions,
                    "results": result
                }
            
            results = all_results
        
        # Clean up temporary files
        if csv_temp_path and os.path.exists(csv_temp_path):
            os.remove(csv_temp_path)
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Enhance with Gemini if available
        enhanced_summary = None
        if orchestrator.genai_model:
            enhanced_response = orchestrator.enhance_response_with_gemini(results, questions)
            enhanced_summary = enhanced_response.get("enhanced_summary")
            results = enhanced_response.get("raw_results", results)
        
        return AnalysisResponse(
            success=True,
            results=results,
            metadata={
                "questions_count": len(questions),
                "csv_file_provided": csv_file is not None,
                "processing_time_seconds": processing_time,
                "analysis_timestamp": datetime.now().isoformat(),
                "files_processed": {
                    "questions_file": questions_file.filename,
                    "csv_file": csv_file.filename if csv_file else None
                }
            },
            enhanced_summary=enhanced_summary
        )
    
    except Exception as e:
        logger.error(f"File analysis failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"File analysis failed: {str(e)}")

@app.post("/analyze/csv-only",
          response_model=AnalysisResponse,
          summary="Analyze CSV data with custom questions",
          description="Upload CSV and provide analysis questions for business intelligence")
async def analyze_csv_with_questions(
    csv_file: UploadFile = File(..., description="CSV or Excel file for analysis"),
    questions: str = Form(..., description="Analysis questions (one per line or comma-separated)"),
    domain: Optional[str] = Form("auto", description="Business domain: 'sales', 'customer', 'financial', 'hr', or 'auto'")
):
    """
    Analyze CSV/Excel files with custom analysis questions.
    
    This endpoint specializes in business data analysis:
    - **Automatic domain detection**: Sales, Customer, Financial, HR, Marketing
    - **Business intelligence**: KPIs, trends, correlations, insights
    - **Advanced visualizations**: Charts, plots, statistical analysis
    - **Multi-format support**: CSV, Excel files with various encodings
    
    Perfect for:
    - Sales performance reports
    - Customer analytics
    - Financial analysis
    - HR metrics and insights
    """
    try:
        start_time = datetime.now()
        
        # Validate file format
        if not csv_file.filename.endswith(('.csv', '.xlsx', '.xls')):
            raise HTTPException(status_code=400, detail="File must be CSV or Excel format")
        
        # Parse questions
        if '\n' in questions:
            question_list = [q.strip() for q in questions.split('\n') if q.strip()]
        else:
            question_list = [q.strip() for q in questions.split(',') if q.strip()]
        
        if not question_list:
            raise HTTPException(status_code=400, detail="No valid questions provided")
        
        # Save file temporarily
        temp_file_path = f"temp_{uuid.uuid4()}_{csv_file.filename}"
        
        with open(temp_file_path, "wb") as buffer:
            csv_content = await csv_file.read()
            buffer.write(csv_content)
        
        # Load and analyze CSV
        csv_module = CSVAnalysisModule()
        csv_data = csv_module.load_and_validate_csv(temp_file_path)
        
        # Perform analysis
        results = csv_module.process_csv_analysis(csv_data, question_list)
        
        # Clean up temporary file
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        # Enhance with Gemini if available
        enhanced_summary = None
        if orchestrator.genai_model:
            enhanced_response = orchestrator.enhance_response_with_gemini({"csv_analysis": results}, question_list)
            enhanced_summary = enhanced_response.get("enhanced_summary")
        
        return AnalysisResponse(
            success=True,
            results=results,
            metadata={
                "module_used": "csv_analysis",
                "questions_count": len(question_list),
                "dataset_shape": list(csv_data.shape),
                "processing_time_seconds": processing_time,
                "analysis_timestamp": datetime.now().isoformat(),
                "file_info": {
                    "filename": csv_file.filename,
                    "columns": list(csv_data.columns),
                    "row_count": len(csv_data)
                }
            },
            enhanced_summary=enhanced_summary
        )
    
    except Exception as e:
        logger.error(f"CSV analysis failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"CSV analysis failed: {str(e)}")

@app.get("/analyze/examples",
         summary="Get example questions and use cases",
         description="Retrieve example questions for different analysis scenarios")
async def get_analysis_examples():
    """
    Get example questions and use cases for different analysis types.
    
    This endpoint provides sample questions to help you understand the capabilities
    of each analysis module and format your questions effectively.
    """
    examples = {
        "web_scraping": {
            "description": "Extract and analyze data from Wikipedia and websites",
            "example_questions": [
                "What are the highest-grossing movies by decade?",
                "Show correlation between movie rank and peak revenue",
                "Create a visualization of billion-dollar movies",
                "Analyze box office trends over time"
            ],
            "supported_sources": ["Wikipedia", "Public websites", "Data tables"]
        },
        "database": {
            "description": "Query large-scale datasets using DuckDB and S3",
            "example_questions": [
                "What is the average case delay in Indian courts?",
                "Show regression analysis of case processing times",
                "Create a scatter plot of case delays by court type",
                "Analyze legal case trends over years"
            ],
            "supported_sources": ["S3 Parquet files", "DuckDB databases", "Large datasets"]
        },
        "csv_analysis": {
            "description": "Analyze business data with automatic domain detection",
            "example_questions": [
                "What is the total sales by region for Q4 2024?",
                "Show customer churn rate by demographics",
                "Analyze employee performance metrics",
                "Create revenue trend visualizations",
                "What is the correlation between age and spending?"
            ],
            "supported_domains": ["Sales", "Customer", "Financial", "HR", "Marketing", "Inventory"]
        },
        "response_formats": {
            "json_object": "Default format with key-value pairs",
            "json_array": "Use 'return json array' in questions",
            "visualizations": "Base64 encoded images for charts",
            "enhanced_summary": "AI-powered insights when Gemini API is configured"
        }
    }
    
    return {
        "success": True,
        "examples": examples,
        "tips": [
            "Be specific in your questions for better results",
            "Use 'show correlation' for statistical analysis",
            "Include 'create chart/visualization' for visual outputs",
            "Mention specific time periods (Q1 2024, etc.) for filtered analysis",
            "Configure Gemini API key for enhanced AI insights"
        ]
    }

# Exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=str(exc.detail),
            error_code=f"HTTP_{exc.status_code}"
        ).dict()
    )

@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal server error occurred during analysis",
            error_code="INTERNAL_ERROR"
        ).dict()
    )

if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Starting Data Analyst Agent API Server...")
    host = os.getenv('HOST', 'localhost')
    port = int(os.getenv('PORT', '8000'))
    debug_mode = os.getenv('DEBUG', 'False').lower() == 'true'
    
    print(f"📊 Features: Web Scraping | Database Queries | CSV Analysis | AI Enhancement")
    print(f"📖 Documentation: http://{host}:{port}/docs")
    print(f"🔍 API Explorer: http://{host}:{port}/redoc")
    
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=port,
        reload=debug_mode,
        log_level=log_level.lower()
    )
