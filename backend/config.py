"""
Configuration module for the FastAPI application.
Loads and manages all configuration settings.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ==================== Database Configuration ====================
DATABASE_URL = os.getenv("DATABASE_URL", "mysql+mysqlconnector://root:password@localhost:3306/ai_data_analyst")
DATABASE_HOST = os.getenv("DATABASE_HOST", "localhost")
DATABASE_USER = os.getenv("DATABASE_USER", "root")
DATABASE_PASSWORD = os.getenv("DATABASE_PASSWORD", "password")
DATABASE_NAME = os.getenv("DATABASE_NAME", "ai_data_analyst")

# ==================== JWT Configuration ====================
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-this-in-production")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))

# ==================== AI API Configuration ====================
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
AI_MODEL = os.getenv("AI_MODEL", "gpt-3.5-turbo")

# ==================== File Upload Configuration ====================
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")
VISUALIZATIONS_DIR = os.getenv("VISUALIZATIONS_DIR", "./visualizations")
MODELS_DIR = os.getenv("MODELS_DIR", "./trained_models")
MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", 10485760))  # 10MB
ALLOWED_EXTENSIONS = set(os.getenv("ALLOWED_EXTENSIONS", "csv,xlsx,xls").split(","))

# ==================== Server Configuration ====================
SERVER_HOST = os.getenv("SERVER_HOST", "0.0.0.0")
SERVER_PORT = int(os.getenv("SERVER_PORT", 8000))
DEBUG = os.getenv("DEBUG", "False").lower() == "true"

# ==================== CORS Configuration ====================
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://localhost:8000",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
]

# ==================== Logging Configuration ====================
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# ==================== Environment ====================
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
IS_PRODUCTION = ENVIRONMENT == "production"


def validate_config():
    """
    Validate configuration on startup.
    """
    issues = []
    
    # Check required directories
    Path(UPLOAD_DIR).mkdir(exist_ok=True)
    Path(VISUALIZATIONS_DIR).mkdir(exist_ok=True)
    Path(MODELS_DIR).mkdir(exist_ok=True)
    
    # Check critical configuration
    if IS_PRODUCTION:
        if SECRET_KEY == "your-secret-key-change-this-in-production":
            issues.append("⚠️  Using default SECRET_KEY in production!")
        
        if DEBUG:
            issues.append("⚠️  Debug mode is enabled in production!")
        
        if not DATABASE_PASSWORD or DATABASE_PASSWORD == "password":
            issues.append("⚠️  Using default or empty database password!")
    
    if issues:
        for issue in issues:
            print(issue)
    
    return len(issues) == 0


if __name__ == "__main__":
    print("Current Configuration:")
    print(f"Environment: {ENVIRONMENT}")
    print(f"Database: {DATABASE_HOST}/{DATABASE_NAME}")
    print(f"Server: {SERVER_HOST}:{SERVER_PORT}")
    print(f"Upload Directory: {UPLOAD_DIR}")
    print(f"Max File Size: {MAX_FILE_SIZE / 1024 / 1024}MB")
    print(f"Allowed Extensions: {', '.join(ALLOWED_EXTENSIONS)}")
    print(f"OpenAI API Configured: {'Yes' if OPENAI_API_KEY else 'No'}")
