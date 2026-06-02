"""
FastAPI Backend for AI Powered Smart Data Analyst Assistant
Main application entry point
"""

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
import logging
from datetime import datetime
from pathlib import Path

from database import init_db, get_db
from routers import auth, datasets, analysis, visualization, ai_assistant, prediction
from schemas import AIQuestion

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app instance
app = FastAPI(
    title="AI Powered Data Analyst Assistant",
    description="A comprehensive backend API for data analysis, visualization, and AI-powered insights",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# ==================== Middleware Configuration ====================

# CORS Configuration - Allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8000",
        "*"  # Allow all origins in development (restrict in production)
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== Event Handlers ====================

@app.on_event("startup")
async def startup_event():
    """
    Initialize database and perform startup tasks.
    """
    logger.info("=" * 50)
    logger.info("Starting AI Powered Data Analyst Assistant")
    logger.info("=" * 50)
    
    try:
        # Initialize database tables
        init_db()
        logger.info("✓ Database initialized successfully")
        
        # Create required directories
        Path("./uploads").mkdir(exist_ok=True)
        Path("./visualizations").mkdir(exist_ok=True)
        Path("./trained_models").mkdir(exist_ok=True)
        Path("./static/charts").mkdir(parents=True, exist_ok=True)
        logger.info("✓ Required directories created")
        
        logger.info("✓ Application startup completed")
        logger.info("=" * 50)
        
    except Exception as e:
        logger.error(f"✗ Startup error: {str(e)}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """
    Perform cleanup tasks on shutdown.
    """
    logger.info("Shutting down application")


# ==================== Exception Handlers ====================

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """
    Handle HTTP exceptions with custom response format.
    """
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "status_code": exc.status_code,
            "timestamp": datetime.utcnow().isoformat()
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """
    Handle general exceptions with custom response format.
    """
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": str(exc),
            "error_type": type(exc).__name__,
            "timestamp": datetime.utcnow().isoformat()
        },
    )


# ==================== Route Inclusion ====================

# Include authentication routes
app.include_router(
    auth.router,
    prefix="/api/v1",
    tags=["Authentication"]
)

# Include dataset routes
app.include_router(
    datasets.router,
    prefix="/api/v1",
    tags=["Datasets"]
)

# Include analysis routes
app.include_router(
    analysis.router,
    prefix="/api/v1",
    tags=["Analysis"]
)

# Include visualization routes
app.include_router(
    visualization.router,
    prefix="/api/v1",
    tags=["Visualizations"]
)

# Include AI assistant routes
app.include_router(
    ai_assistant.router,
    prefix="/api/v1",
    tags=["AI Assistant"]
)

# Include prediction routes
app.include_router(
    prediction.router,
    prefix="/api/v1",
    tags=["Predictions"]
)

# ==================== Static Files ====================

# Serve static files (charts, etc.)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Serve visualization charts
app.mount("/charts", StaticFiles(directory="visualizations"), name="charts")


# ==================== Health and Info Routes ====================

@app.get("/", tags=["General"], include_in_schema=False)
async def root():
    """Redirect the root URL to the web UI."""
    return RedirectResponse(url="/static/index.html", status_code=status.HTTP_307_TEMPORARY_REDIRECT)


@app.get("/app", tags=["General"], include_in_schema=False)
async def app_ui():
    """Serve the main UI directly."""
    return FileResponse("static/index.html")


@app.get("/health", tags=["General"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "service": "AI Data Analyst Backend"
    }


@app.post("/api/v1/ask", tags=["AI Assistant"], include_in_schema=False)
async def ask_ai_compat(
    ai_question: AIQuestion,
    db=Depends(get_db),
    email: str = Depends(auth.get_current_user_email)
):
    """Backward-compatible Ask AI route for older frontend code."""
    return await ai_assistant.ask_ai_assistant(ai_question=ai_question, db=db, email=email)


@app.get("/api/v1/status", tags=["General"])
async def api_status():
    """Get API status and available endpoints."""
    return {
        "status": "operational",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
        "endpoints": {
            "authentication": {
                "register": "POST /api/v1/auth/register",
                "login": "POST /api/v1/auth/login",
                "current_user": "GET /api/v1/auth/me"
            },
            "datasets": {
                "upload": "POST /api/v1/datasets/upload",
                "list": "GET /api/v1/datasets",
                "get": "GET /api/v1/datasets/{dataset_id}",
                "delete": "DELETE /api/v1/datasets/{dataset_id}"
            },
            "analysis": {
                "summary": "GET /api/v1/analyze/{dataset_id}/summary",
                "missing_values": "GET /api/v1/analyze/{dataset_id}/missing-values",
                "duplicates": "GET /api/v1/analyze/{dataset_id}/duplicates",
                "correlations": "GET /api/v1/analyze/{dataset_id}/correlations"
            },
            "visualizations": {
                "bar_chart": "POST /api/v1/visualize/{dataset_id}/bar",
                "line_chart": "POST /api/v1/visualize/{dataset_id}/line",
                "pie_chart": "POST /api/v1/visualize/{dataset_id}/pie",
                "histogram": "POST /api/v1/visualize/{dataset_id}/histogram"
            },
            "ai_assistant": {
                "ask": "POST /api/v1/ai/ask",
                "insights": "GET /api/v1/ai/{dataset_id}/insights"
            },
            "predictions": {
                "train": "POST /api/v1/predict/train",
                "predict": "POST /api/v1/predict/single"
            }
        }
    }


# ==================== Static Files ====================

# Serve uploaded files (in production, use proper file serving solution)
try:
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")
except Exception as e:
    logger.warning(f"Could not mount uploads directory: {e}")

try:
    app.mount("/visualizations", StaticFiles(directory="visualizations"), name="visualizations")
except Exception as e:
    logger.warning(f"Could not mount visualizations directory: {e}")


# ==================== Documentation Routes ====================

@app.get("/api/v1/docs/features", tags=["Documentation"])
async def features():
    """Get list of available features."""
    return {
        "features": [
            {
                "name": "User Authentication",
                "description": "JWT-based authentication with bcrypt password hashing",
                "endpoints": ["POST /auth/register", "POST /auth/login"]
            },
            {
                "name": "File Upload",
                "description": "Upload CSV and Excel files with automatic metadata extraction",
                "endpoints": ["POST /datasets/upload", "GET /datasets"]
            },
            {
                "name": "Data Analysis",
                "description": "Statistical analysis, missing value detection, duplicate detection",
                "endpoints": ["GET /analyze/{id}/summary", "GET /analyze/{id}/missing-values"]
            },
            {
                "name": "Data Visualization",
                "description": "Interactive charts using Plotly (bar, line, pie, scatter, heatmap)",
                "endpoints": ["POST /visualize/{id}/bar", "POST /visualize/{id}/line"]
            },
            {
                "name": "AI Assistant",
                "description": "Ask questions about data, get insights and recommendations",
                "endpoints": ["POST /ai/ask", "GET /ai/{id}/insights"]
            },
            {
                "name": "Machine Learning",
                "description": "Train models, make predictions using Linear Regression",
                "endpoints": ["POST /predict/train", "POST /predict/single"]
            }
        ]
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
