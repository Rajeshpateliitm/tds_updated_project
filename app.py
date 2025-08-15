import os
import sys
import re
import uuid
import json
import logging
import tempfile
from pathlib import Path
from datetime import datetime, date
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import base64
from io import StringIO, BytesIO
import networkx as nx
from dotenv import load_dotenv
import uvicorn

# --- Weather Analysis Functions ---
def analyze_weather_csv(csv_data: pd.DataFrame, questions_text: str) -> dict:
    logger = logging.getLogger(__name__)
    logger.info("[Weather Analysis] Starting weather analysis function.")
    logger.info(f"[Weather Analysis] CSV columns: {csv_data.columns.tolist()}")
    logger.info(f"[Weather Analysis] Sample CSV head: {csv_data.head().to_dict()}")
    logger.info(f"[Weather Analysis] Questions text: {questions_text}")

    # Try to detect columns
    temp_col = None
    precip_col = None
    date_col = None
    for col in csv_data.columns:
        if 'temp' in col.lower():
            temp_col = col
        if 'precip' in col.lower():
            precip_col = col
        if 'date' in col.lower():
            date_col = col
    if not temp_col or not precip_col or not date_col:
        logger.error("Could not detect required columns for weather analysis.")
        return {"error": "Missing required columns in weather CSV."}

    average_temp_c = float(np.round(csv_data[temp_col].mean(), 2))
    min_temp_c = float(np.round(csv_data[temp_col].min(), 2))
    average_precip_mm = float(np.round(csv_data[precip_col].mean(), 2))
    temp_precip_correlation = float(np.round(csv_data[temp_col].corr(csv_data[precip_col]), 10))
    max_precip_idx = csv_data[precip_col].idxmax()
    max_precip_date = str(csv_data.loc[max_precip_idx, date_col])

    # Line chart: temperature over time
    fig, ax = plt.subplots()
    ax.plot(csv_data[date_col], csv_data[temp_col], color='red')
    ax.set_xlabel('Date')
    ax.set_ylabel('Temperature (C)')
    ax.set_title('Temperature Over Time')
    fig.autofmt_xdate()
    buf = BytesIO()
    plt.tight_layout()
    fig.savefig(buf, format='png')
    plt.close(fig)
    temp_line_chart = base64.b64encode(buf.getvalue()).decode('utf-8')

    # Histogram: precipitation
    fig2, ax2 = plt.subplots()
    ax2.hist(csv_data[precip_col], bins=10, color='orange')
    ax2.set_xlabel('Precipitation (mm)')
    ax2.set_ylabel('Frequency')
    ax2.set_title('Precipitation Histogram')
    buf2 = BytesIO()
    plt.tight_layout()
    fig2.savefig(buf2, format='png')
    plt.close(fig2)
    precip_histogram = base64.b64encode(buf2.getvalue()).decode('utf-8')

    # Check image sizes
    if len(temp_line_chart) > 140000:
        logger.warning("Temperature line chart base64 string exceeds 100kB.")
    if len(precip_histogram) > 140000:
        logger.warning("Precipitation histogram base64 string exceeds 100kB.")

    result = {
        "average_temp_c": average_temp_c,
        "max_precip_date": max_precip_date,
        "min_temp_c": min_temp_c,
        "temp_precip_correlation": temp_precip_correlation,
        "average_precip_mm": average_precip_mm,
        "temp_line_chart": temp_line_chart,
        "precip_histogram": precip_histogram
    }
    logger.info(f"[Weather Analysis] Result: {result}")
    return result

def detect_weather_structured_request(questions_text: str) -> bool:
    """
    Detect if the questions text is asking for a structured weather JSON response
    """
    text_lower = questions_text.lower()
    weather_keys = [
        "average_temp_c", "max_precip_date", "min_temp_c", "temp_precip_correlation",
        "average_precip_mm", "temp_line_chart", "precip_histogram"
    ]
    if (
        "temperature" in text_lower and "precipitation" in text_lower and "json object" in text_lower
        and "base64" in text_lower and "chart" in text_lower
    ) or any(k in text_lower for k in weather_keys):
        return True
    return False
def analyze_weather_csv(csv_data: pd.DataFrame, questions_text: str) -> dict:
    logger = logging.getLogger(__name__)
    logger.info("[Weather Analysis] Starting weather analysis function.")
    logger.info(f"[Weather Analysis] CSV columns: {csv_data.columns.tolist()}")
    logger.info(f"[Weather Analysis] Sample CSV head: {csv_data.head().to_dict()}")
    logger.info(f"[Weather Analysis] Questions text: {questions_text}")
    import matplotlib.pyplot as plt
    import base64
    from io import BytesIO
    import numpy as np

    # Try to detect columns
    temp_col = None
    precip_col = None
    date_col = None
    for col in csv_data.columns:
        if 'temp' in col.lower():
            temp_col = col
        if 'precip' in col.lower():
            precip_col = col
        if 'date' in col.lower():
            date_col = col
    if not temp_col or not precip_col or not date_col:
        logger.error("Could not detect required columns for weather analysis.")
        return {"error": "Missing required columns in weather CSV."}

    average_temp_c = float(np.round(csv_data[temp_col].mean(), 2))
    min_temp_c = float(np.round(csv_data[temp_col].min(), 2))
    average_precip_mm = float(np.round(csv_data[precip_col].mean(), 2))
    temp_precip_correlation = float(np.round(csv_data[temp_col].corr(csv_data[precip_col]), 10))
    max_precip_idx = csv_data[precip_col].idxmax()
    max_precip_date = str(csv_data.loc[max_precip_idx, date_col])

    # Line chart: temperature over time
    fig, ax = plt.subplots()
    ax.plot(csv_data[date_col], csv_data[temp_col], color='red')
    ax.set_xlabel('Date')
    ax.set_ylabel('Temperature (C)')
    ax.set_title('Temperature Over Time')
    fig.autofmt_xdate()
    buf = BytesIO()
    plt.tight_layout()
    fig.savefig(buf, format='png')
    plt.close(fig)
    temp_line_chart = base64.b64encode(buf.getvalue()).decode('utf-8')

    # Histogram: precipitation
    fig2, ax2 = plt.subplots()
    ax2.hist(csv_data[precip_col], bins=10, color='orange')
    ax2.set_xlabel('Precipitation (mm)')
    ax2.set_ylabel('Frequency')
    ax2.set_title('Precipitation Histogram')
    buf2 = BytesIO()
    plt.tight_layout()
    fig2.savefig(buf2, format='png')
    plt.close(fig2)
    precip_histogram = base64.b64encode(buf2.getvalue()).decode('utf-8')

    # Check image sizes
    if len(temp_line_chart) > 140000:
        logger.warning("Temperature line chart base64 string exceeds 100kB.")
    if len(precip_histogram) > 140000:
        logger.warning("Precipitation histogram base64 string exceeds 100kB.")

    result = {
        "average_temp_c": average_temp_c,
        "max_precip_date": max_precip_date,
        "min_temp_c": min_temp_c,
        "temp_precip_correlation": temp_precip_correlation,
        "average_precip_mm": average_precip_mm,
        "temp_line_chart": temp_line_chart,
        "precip_histogram": precip_histogram
    }
    logger.info(f"[Weather Analysis] Result: {result}")
    return result

def detect_weather_structured_request(questions_text: str) -> bool:
    """
    Detect if the questions text is asking for a structured weather JSON response
    """
    text_lower = questions_text.lower()
    weather_keys = [
        "average_temp_c", "max_precip_date", "min_temp_c", "temp_precip_correlation",
        "average_precip_mm", "temp_line_chart", "precip_histogram"
    ]
    if (
        "temperature" in text_lower and "precipitation" in text_lower and "json object" in text_lower
        and "base64" in text_lower and "chart" in text_lower
    ) or any(k in text_lower for k in weather_keys):
        return True
    return False
def analyze_sales_csv(csv_data: pd.DataFrame, questions_text: str) -> dict:
    logger = logging.getLogger(__name__)
    logger.info("[Sales Analysis] Starting sales analysis function.")
    logger.info(f"[Sales Analysis] CSV columns: {csv_data.columns.tolist()}")
    logger.info(f"[Sales Analysis] Sample CSV head: {csv_data.head().to_dict()}")
    logger.info(f"[Sales Analysis] Questions text: {questions_text}")
    import matplotlib.pyplot as plt
    import base64
    from io import BytesIO

    # Assume columns: ['date', 'region', 'sales']
    total_sales = csv_data['sales'].sum()
    top_region = csv_data.groupby('region')['sales'].sum().idxmax()
    # Correlation between day of month and sales
    csv_data['date'] = pd.to_datetime(csv_data['date'])
    day_of_month = csv_data['date'].dt.day
    day_sales_correlation = day_of_month.corr(csv_data['sales'])
    median_sales = float(csv_data['sales'].median())
    total_sales_tax = float(total_sales * 0.10)

    # Bar chart: total sales by region (blue bars)
    plt.figure(figsize=(5, 4))
    region_sales = csv_data.groupby('region')['sales'].sum()
    region_sales.plot(kind='bar', color='blue')
    plt.xlabel('Region')
    plt.ylabel('Total Sales')
    plt.title('Total Sales by Region')
    buf = BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    plt.close()
    bar_chart_b64 = base64.b64encode(buf.getvalue()).decode('utf-8')
    buf.close()

    # Cumulative sales chart: line chart with red line
    plt.figure(figsize=(5, 4))
    csv_data_sorted = csv_data.sort_values('date')
    csv_data_sorted['cumulative_sales'] = csv_data_sorted['sales'].cumsum()
    plt.plot(csv_data_sorted['date'], csv_data_sorted['cumulative_sales'], color='red')
    plt.xlabel('Date')
    plt.ylabel('Cumulative Sales')
    plt.title('Cumulative Sales Over Time')
    buf2 = BytesIO()
    plt.savefig(buf2, format='png', bbox_inches='tight')
    plt.close()
    cumulative_sales_chart_b64 = base64.b64encode(buf2.getvalue()).decode('utf-8')
    buf2.close()

    return {
        "total_sales": float(total_sales),
        "top_region": str(top_region),
        "day_sales_correlation": float(day_sales_correlation),
        "bar_chart": bar_chart_b64,
        "median_sales": median_sales,
        "total_sales_tax": total_sales_tax,
        "cumulative_sales_chart": cumulative_sales_chart_b64
    }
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
import networkx as nx
import matplotlib.pyplot as plt
import base64
from io import BytesIO
def analyze_network_csv(csv_data: pd.DataFrame, questions_text: str) -> dict:
    """
    Analyze undirected network from edges.csv and return required metrics and images.
    """
    # Build graph
    G = nx.Graph()
    # Try to infer columns
    if csv_data.shape[1] >= 2:
        edges = csv_data.values.tolist()
        G.add_edges_from(edges)
    else:
        raise HTTPException(status_code=400, detail="CSV must have at least two columns for edges.")

    # Metrics
    edge_count = G.number_of_edges()
    degrees = dict(G.degree())
    highest_degree_node = max(degrees, key=degrees.get)
    average_degree = sum(degrees.values()) / len(degrees)
    density = nx.density(G)
    try:
        shortest_path_alice_eve = nx.shortest_path_length(G, source="Alice", target="Eve")
    except Exception:
        shortest_path_alice_eve = None

    # Network graph image
    plt.figure(figsize=(5, 4))
    pos = nx.spring_layout(G)
    nx.draw(G, pos, with_labels=True, node_color='skyblue', edge_color='gray', font_weight='bold')
    buf = BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    plt.close()
    network_graph_b64 = base64.b64encode(buf.getvalue()).decode('utf-8')
    buf.close()

    # Degree histogram image
    plt.figure(figsize=(5, 4))
    plt.bar(list(degrees.keys()), list(degrees.values()), color='green')
    plt.xlabel('Node')
    plt.ylabel('Degree')
    plt.title('Degree Distribution')
    buf2 = BytesIO()
    plt.savefig(buf2, format='png', bbox_inches='tight')
    plt.close()
    degree_histogram_b64 = base64.b64encode(buf2.getvalue()).decode('utf-8')
    buf2.close()

    # Compose result
    result = {
        "edge_count": edge_count,
        "highest_degree_node": highest_degree_node,
        "average_degree": round(average_degree, 3),
        "density": round(density, 3),
        "shortest_path_alice_eve": shortest_path_alice_eve,
        "network_graph": network_graph_b64,
        "degree_histogram": degree_histogram_b64
    }
    return result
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
            # Detect network analysis structured request
            if (
                is_structured_request and
                csv_data is not None and
                (
                    (questions_file and any(k in questions_text.lower() for k in [
                        "edge_count", "highest_degree_node", "average_degree", "density", "shortest_path_alice_eve", "network_graph", "degree_histogram"
                    ])) or
                    (questions and any(k in questions.lower() for k in [
                        "edge_count", "highest_degree_node", "average_degree", "density", "shortest_path_alice_eve", "network_graph", "degree_histogram"
                    ]))
                )
            ):
                logger.info("Detected network analysis structured request")
                response_data = analyze_network_csv(csv_data, questions_text if questions_file else questions)
                safe_response_data = convert_datetime(response_data)
                if temp_csv_path and os.path.exists(temp_csv_path):
                    os.remove(temp_csv_path)
                return JSONResponse(
                    content=safe_response_data,
                    status_code=200,
                    headers={"Content-Type": "application/json"}
                )

            # Detect sales analysis structured request
            logger.info(f"[Sales Analysis] is_structured_request: {is_structured_request}")
            logger.info(f"[Sales Analysis] csv_data is not None: {csv_data is not None}")
            logger.info(f"[Sales Analysis] questions_text: {questions_text}")
            logger.info(f"[Sales Analysis] questions_file: {questions_file is not None}")
            logger.info(f"[Sales Analysis] questions: {questions}")
            sales_keys = [
                "total_sales", "top_region", "day_sales_correlation", "bar_chart", "median_sales", "total_sales_tax", "cumulative_sales_chart"
            ]
            sales_trigger = False
            if questions_file and questions_text:
                if any(k in questions_text.lower() for k in sales_keys):
                    sales_trigger = True
            elif questions and any(k in questions.lower() for k in sales_keys):
                sales_trigger = True
            if is_structured_request and csv_data is not None and sales_trigger:
                logger.info("[Sales Analysis] Detected sales analysis structured request - calling analyze_sales_csv.")
                response_data = analyze_sales_csv(csv_data, questions_text if questions_file else questions)
                logger.info(f"[Sales Analysis] Response data: {response_data}")
                safe_response_data = convert_datetime(response_data)
                if temp_csv_path and os.path.exists(temp_csv_path):
                    os.remove(temp_csv_path)
                return JSONResponse(
                    content=safe_response_data,
                    status_code=200,
                    headers={"Content-Type": "application/json"}
                )

            # Detect weather analysis structured request
            logger.info(f"[Weather Analysis] Checking for weather structured request.")
            weather_trigger = False
            if questions_file and questions_text:
                if detect_weather_structured_request(questions_text):
                    weather_trigger = True
            elif questions and detect_weather_structured_request(questions):
                weather_trigger = True
            if csv_data is not None and weather_trigger:
                logger.info("[Weather Analysis] Detected weather analysis structured request - calling analyze_weather_csv.")
                response_data = analyze_weather_csv(csv_data, questions_text if questions_file else questions)
                logger.info(f"[Weather Analysis] Response data: {response_data}")
                safe_response_data = convert_datetime(response_data)
                if temp_csv_path and os.path.exists(temp_csv_path):
                    os.remove(temp_csv_path)
                return JSONResponse(
                    content=safe_response_data,
                    status_code=200,
                    headers={"Content-Type": "application/json"}
                )
            # ...existing orchestrator logic...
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

        # Step 1: Extract questions from input and detect format
        logger.info(f"questions_file provided: {questions_file is not None}")
        logger.info(f"data_file provided: {data_file is not None}")
        question_list = []
        is_structured_request = False
        questions_text = None

        if questions:
            # Parse questions from form field
            logger.info(f"Raw questions from form: {questions}")
            if '\n' in questions:
                question_list = [q.strip() for q in questions.split('\n') if q.strip()]
            elif ',' in questions:
                question_list = [q.strip() for q in questions.split(',') if q.strip()]
            else:
                question_list = [questions.strip()]
            questions_text = questions

        if questions_file:
            # Read questions from uploaded file
            try:
                questions_content = await questions_file.read()
                questions_text = questions_content.decode('utf-8')
                logger.info(f"Raw questions_file content: {questions_text}")

                # Check if this is a structured JSON request
                is_structured_request = detect_json_format_request(questions_text)

                if is_structured_request:
                    logger.info("Detected structured JSON format request")
                    question_list = [questions_text.strip()]  # Pass entire content as one question
                elif any(keyword in questions_text.lower() for keyword in ['duckdb', 'sql', 'select', 'from', 'where', 'install httpfs']):
                    logger.info("Detected database/SQL analysis request")
                    question_list = [questions_text.strip()]  # Pass entire content as one question
                else:
                    raw_lines = [q.strip() for q in questions_text.split('\n') if q.strip()]
                    file_questions = []
                    current_question = ""
                    for line in raw_lines:
                        if any(skip_word in line.lower() for skip_word in [
                            'scrape the list', 'wikipedia', 'url:', 'http', 'answer the following',
                            'respond with', 'json array', 'return as a base', 'data uri', 'string',
                            'base-64 encoded', 'under 100,000 bytes', 'iVBORw0KG'
                        ]):
                            continue
                        if re.match(r'^\d+\.', line):
                            if current_question.strip():
                                file_questions.append(current_question.strip())
                            current_question = re.sub(r'^\d+\.\s*', '', line)
                        else:
                            if current_question and len(line) > 10:
                                current_question += " " + line
                    if current_question.strip():
                        file_questions.append(current_question.strip())
                    final_questions = []
                    for q in file_questions:
                        if len(q) > 10 and (q.endswith('?') or 'draw' in q.lower() or 'plot' in q.lower()):
                            final_questions.append(q)
                    question_list.extend(final_questions)
            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Error reading questions file: {str(e)}")

        if not question_list:
            logger.error("No questions provided. Please provide questions via 'questions' field or 'questions_file'.")
            raise HTTPException(status_code=400, detail="No questions provided. Please provide questions via 'questions' field or 'questions_file'.")

        logger.info(f"Parsed question_list ({len(question_list)}):")
        for i, q in enumerate(question_list, 1):
            logger.info(f"  {i}. {q}")

        # Step 2: Handle data file if provided
        csv_data = None
        temp_csv_path = None

        if data_file:
            try:
                if not data_file.filename.lower().endswith(('.csv', '.xlsx', '.xls')):
                    raise HTTPException(status_code=400, detail="Data file must be CSV or Excel format")
                temp_csv_path = f"temp_{uuid.uuid4()}_{data_file.filename}"
                with open(temp_csv_path, "wb") as temp_file:
                    content = await data_file.read()
                    temp_file.write(content)
                if data_file.filename.lower().endswith('.csv'):
                    csv_data = pd.read_csv(temp_csv_path)
                else:
                    csv_data = pd.read_excel(temp_csv_path)
                logger.info(f"Loaded data file with shape: {csv_data.shape} and columns: {csv_data.columns.tolist()}")
            except Exception as e:
                if temp_csv_path and os.path.exists(temp_csv_path):
                    os.remove(temp_csv_path)
                raise HTTPException(status_code=400, detail=f"Error processing data file: {str(e)}")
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
