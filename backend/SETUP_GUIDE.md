# AI Powered Smart Data Analyst Assistant - Complete Setup Guide

## Project Overview

This is a complete backend implementation for an **AI Powered Smart Data Analyst Assistant** built with FastAPI. It provides a comprehensive solution for:

- 👤 User authentication and management
- 📁 Dataset upload and management
- 📊 Data analysis and processing
- 📈 Interactive visualizations
- 🤖 AI-powered insights and recommendations
- 🧠 Machine learning predictions

## Quick Start

### 1. Prerequisites

- Python 3.9+
- MySQL 8.0+
- pip (Python package manager)

### 2. Installation (5 minutes)

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file (copy from .env.example and update)
copy .env.example .env
# Edit .env with your database credentials
```

### 3. Database Setup

```bash
# Create MySQL database
mysql -u root -p
> CREATE DATABASE ai_data_analyst;
> EXIT;

# Run setup script (automatically initializes tables)
python setup.py
```

### 4. Start the Server

```bash
python main.py
```

The API will be available at: **http://localhost:8000**

- API Documentation: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

## Project Structure

```
backend/
├── main.py                      # FastAPI application
├── database.py                  # Database configuration
├── models/                      # SQLAlchemy models source package
├── schemas.py                   # Pydantic schemas
├── auth.py                      # Authentication logic
├── config.py                    # Configuration settings
├── utils.py                     # Utility functions
├── requirements.txt             # Python dependencies
├── .env                        # Environment variables
├── .env.example                # Example env file
├── setup.py                    # Setup and initialization script
├── test_api.py                 # API testing script
├── Dockerfile                  # Docker configuration
├── docker-compose.yml          # Docker Compose configuration
├── README.md                   # Project readme
├── SETUP_GUIDE.md             # This file
│
├── routers/                    # API route handlers
│   ├── auth.py                # Authentication endpoints
│   ├── datasets.py            # Dataset management
│   ├── analysis.py            # Data analysis
│   ├── visualization.py       # Visualizations
│   ├── ai_assistant.py        # AI features
│   └── prediction.py          # ML predictions
│
├── services/                   # Business logic
│   ├── file_service.py              # File handling
│   ├── analysis_service.py          # Analysis operations
│   ├── visualization_service.py     # Chart generation
│   ├── ai_service.py                # AI operations
│   └── prediction_service.py        # ML operations
│
├── uploads/                    # User uploaded files (created at runtime)
├── visualizations/             # Generated charts (created at runtime)
└── trained_models/             # Trained ML models (created at runtime)
```

## Core Features & Endpoints

### 🔐 Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Register new user |
| POST | `/auth/login` | Login and get JWT token |
| GET | `/auth/me` | Get current user info |

### 📁 Dataset Management

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/datasets/upload` | Upload CSV/Excel file |
| GET | `/datasets` | List user's datasets |
| GET | `/datasets/{id}` | Get dataset details |
| DELETE | `/datasets/{id}` | Delete dataset |

### 📊 Data Analysis

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/analyze/{id}/summary` | Get summary statistics |
| GET | `/analyze/{id}/missing-values` | Detect missing values |
| GET | `/analyze/{id}/duplicates` | Find duplicates |
| GET | `/analyze/{id}/correlations` | Correlation analysis |
| POST | `/analyze/{id}/clean` | Clean dataset |
| GET | `/analyze/{id}/data-types` | Analyze data types |

### 📈 Visualizations

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/visualize/{id}/bar` | Create bar chart |
| POST | `/visualize/{id}/line` | Create line chart |
| POST | `/visualize/{id}/pie` | Create pie chart |
| POST | `/visualize/{id}/histogram` | Create histogram |
| POST | `/visualize/{id}/scatter` | Create scatter plot |
| POST | `/visualize/{id}/heatmap` | Create heatmap |
| GET | `/visualize/{id}/charts` | List visualizations |

### 🤖 AI Assistant

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/ai/ask` | Ask AI about data |
| GET | `/ai/{id}/insights` | Get data insights |
| GET | `/ai/{id}/summary` | Get AI summary |

### 🧠 Machine Learning

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/predict/train` | Train regression model |
| GET | `/predict/list/{id}` | List trained models |
| POST | `/predict/single` | Make prediction |
| POST | `/predict/batch/{id}` | Batch predictions |
| POST | `/predict/evaluate/{id}` | Evaluate model |

## API Usage Examples

### 1. Register and Login

```bash
# Register
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "password": "SecurePass123!"
  }'

# Login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "SecurePass123!"
  }'

# Response includes access_token - save for authenticated requests
```

### 2. Upload Dataset

```bash
TOKEN="your_access_token_here"

curl -X POST "http://localhost:8000/api/v1/datasets/upload" \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@data.csv" \
  -F "description=Sales Data 2024"
```

### 3. Analyze Data

```bash
TOKEN="your_access_token_here"
DATASET_ID=1

# Get summary
curl -X GET "http://localhost:8000/api/v1/analyze/$DATASET_ID/summary" \
  -H "Authorization: Bearer $TOKEN"

# Get missing values
curl -X GET "http://localhost:8000/api/v1/analyze/$DATASET_ID/missing-values" \
  -H "Authorization: Bearer $TOKEN"
```

### 4. Create Visualization

```bash
TOKEN="your_access_token_here"
DATASET_ID=1

curl -X POST "http://localhost:8000/api/v1/visualize/$DATASET_ID/bar" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "x_column": "Category",
    "y_column": "Sales",
    "title": "Sales by Category"
  }'
```

### 5. Ask AI Assistant

```bash
TOKEN="your_access_token_here"
DATASET_ID=1

curl -X POST "http://localhost:8000/api/v1/ai/ask" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "dataset_id": '$DATASET_ID',
    "question": "What is the average value?",
    "use_ai_api": false
  }'
```

### 6. Train ML Model

```bash
TOKEN="your_access_token_here"
DATASET_ID=1

curl -X POST "http://localhost:8000/api/v1/predict/train" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "dataset_id": '$DATASET_ID',
    "target_column": "Price",
    "feature_columns": ["Size", "Bedrooms", "Age"],
    "model_type": "linear_regression"
  }'
```

## Testing the API

### Using the Interactive Documentation

1. Start the server: `python main.py`
2. Open http://localhost:8000/api/docs in your browser
3. Use the "Try it out" button to test endpoints
4. Authentication is handled automatically via "Authorize" button

### Using the Test Script

```bash
# Make sure server is running in another terminal
python test_api.py
```

This runs a comprehensive test suite of all endpoints.

## Configuration

### Environment Variables (.env)

```env
# Database
DATABASE_URL=mysql+mysqlconnector://user:pass@localhost:3306/ai_data_analyst
DATABASE_HOST=localhost
DATABASE_USER=root
DATABASE_PASSWORD=your_password
DATABASE_NAME=ai_data_analyst

# Security
SECRET_KEY=your-random-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# AI
OPENAI_API_KEY=sk-...  # Optional, for AI features

# File Upload
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760
ALLOWED_EXTENSIONS=csv,xlsx,xls

# Server
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
DEBUG=False
ENVIRONMENT=development
```

## Docker Deployment

### Using Docker Compose (Recommended)

```bash
# Start all services
docker-compose up

# Access at http://localhost:8000
```

### Using Docker Only

```bash
# Build image
docker build -t ai-analyst:latest .

# Run container
docker run -p 8000:8000 \
  -e DATABASE_URL=mysql+mysqlconnector://user:pass@db:3306/ai_data_analyst \
  ai-analyst:latest
```

## Common Issues & Solutions

### 1. Database Connection Error

**Problem**: `Can't connect to MySQL server`

**Solution**:
- Ensure MySQL is running
- Check DATABASE_URL in .env
- Verify username and password
- Check MySQL is listening on expected port

### 2. Port Already in Use

**Problem**: `Address already in use`

**Solution**:
```bash
# Change port in .env
SERVER_PORT=8001

# Or kill process using port 8000
# Windows: netstat -ano | findstr :8000
# macOS/Linux: lsof -i :8000
```

### 3. File Upload Fails

**Problem**: `Error uploading file`

**Solution**:
- Ensure `uploads/` directory exists
- Check file type is CSV or Excel
- Verify MAX_FILE_SIZE setting
- Check disk space

### 4. Model Training Fails

**Problem**: `Error training model`

**Solution**:
- Ensure target column exists in dataset
- Check feature columns are numeric
- Verify sufficient data (>10 rows)
- Remove missing values before training

## Security Best Practices

### For Production:

1. **Change SECRET_KEY**: Generate a strong random string
   ```python
   import secrets
   secrets.token_urlsafe(32)
   ```

2. **Use HTTPS**: Enable SSL/TLS certificates

3. **Set stronger CORS**: Restrict to specific domains
   ```python
   allow_origins=["https://yourdomain.com"]
   ```

4. **Database Security**:
   - Use strong passwords
   - Limit database access
   - Regular backups

5. **Rate Limiting**: Implement request rate limits

6. **Input Validation**: Always validate user inputs

7. **Logging**: Monitor application logs

## Performance Tips

1. **Database Indexing**: Add indexes on frequently queried columns
2. **Caching**: Implement caching for repeated analyses
3. **Async Operations**: Use async for long-running tasks
4. **Connection Pooling**: Configured by default in SQLAlchemy
5. **File Compression**: Compress large uploaded files

## Extending the Application

### Adding a New Analysis Method

1. Add method to `services/analysis_service.py`
2. Create endpoint in `routers/analysis.py`
3. Add Pydantic schema in `schemas.py` if needed

### Adding a New Visualization Type

1. Extend `services/visualization_service.py`
2. Create endpoint in `routers/visualization.py`
3. Test with sample data

### Adding New ML Model

1. Extend `services/prediction_service.py` with new model type
2. Update training endpoint in `routers/prediction.py`
3. Implement evaluation metrics

## Monitoring & Maintenance

### Logs

```bash
# Check application logs
# Logs are output to console and can be written to file
tail -f application.log
```

### Database

```bash
# Check database size
SELECT 
    table_name,
    ROUND((data_length + index_length) / 1024 / 1024, 2) AS size_mb
FROM information_schema.tables
WHERE table_schema = 'ai_data_analyst';

# Clean old uploads
DELETE FROM datasets WHERE upload_date < DATE_SUB(NOW(), INTERVAL 90 DAY);
```

## Support & Resources

- **API Docs**: http://localhost:8000/api/docs
- **FastAPI**: https://fastapi.tiangolo.com/
- **SQLAlchemy**: https://www.sqlalchemy.org/
- **Pandas**: https://pandas.pydata.org/
- **Scikit-learn**: https://scikit-learn.org/

## License

MIT License - Free for personal and commercial use

## Next Steps

1. ✅ Start the server
2. ✅ Explore the interactive API documentation
3. ✅ Create your first user account
4. ✅ Upload a sample dataset
5. ✅ Run different analyses
6. ✅ Generate visualizations
7. ✅ Train ML models
8. ✅ Get AI-powered insights

Happy analyzing! 🚀
