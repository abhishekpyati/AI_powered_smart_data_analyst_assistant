# AI Powered Smart Data Analyst Assistant - Backend

A comprehensive FastAPI backend for data analysis, visualization, and AI-powered insights. This application provides a complete solution for uploading datasets, performing statistical analysis, generating visualizations, and using machine learning for predictions.

## 🆕 Recent Improvements (v1.1.0)

### ✨ UI/UX Enhancements
- **Modern Dashboard**: Clean, structured UI with Tailwind CSS
- **Summary Cards**: Visual display of dataset statistics (rows, columns, memory usage)
- **Column Tags**: Interactive column name display
- **Data Types Table**: Organized data type information
- **Loading States**: Improved user feedback with spinners and disabled states
- **Error Handling**: Better error messages and user notifications

### 📊 Automatic Chart Generation
- **Smart Chart Detection**: Automatically generates bar, line, and pie charts based on data types
- **Chart Service**: New `chart_service.py` for automatic visualization creation
- **Static File Serving**: Charts saved as PNG images in `/static/charts/`
- **Chart API Integration**: Charts included in analysis response

### 🧠 AI Insights (No API Required)
- **Basic Insights**: Highest/lowest values, most frequent categories
- **Data Quality Checks**: Missing values, duplicates detection
- **Smart Analysis**: Automatic trend detection and recommendations
- **Insight Display**: Bullet-point insights in dashboard

### 🎛️ Custom Chart Controls (Bonus)
- **Column Selection**: Dropdowns for X/Y axis selection
- **Chart Types**: Bar, Line, Pie chart options
- **Dynamic Generation**: Create custom charts on-demand
- **Chart Gallery**: Display multiple charts in responsive grid

### 🔧 Backend Improvements
- **Chart Service**: Automated chart generation with Matplotlib
- **Static Files**: Proper serving of chart images
- **Enhanced Analysis API**: Returns structured data with charts and insights
- **Directory Management**: Automatic creation of required folders

## 🚀 Features

### Authentication & User Management
- JWT-based authentication
- Bcrypt password hashing
- Secure login and registration
- Protected endpoints

### Dataset Management
- Upload CSV and Excel files
- Automatic metadata extraction
- File storage and management
- Dataset versioning

### Data Analysis
- Summary statistics
- Missing value detection and handling
- Duplicate row detection
- Data type analysis
- Correlation analysis
- Data cleaning operations

### Data Visualization
- Interactive charts using Plotly
- Bar charts
- Line charts
- Pie charts
- Histograms
- Scatter plots
- Correlation heatmaps

### AI Assistant
- Natural language queries about data
- Pandas-based analysis for structured queries
- Integration with OpenAI API
- Automatic insights generation
- Data recommendations

### Machine Learning
- Linear Regression model training
- Model evaluation metrics (R², RMSE, MAE)
- Single and batch predictions
- Feature importance analysis
- Model persistence and loading

## 📋 Tech Stack

- **FastAPI** - Modern Python web framework
- **SQLAlchemy** - ORM for database operations
- **MySQL** - Relational database
- **Pandas & NumPy** - Data processing
- **Scikit-learn** - Machine learning
- **Plotly & Matplotlib** - Visualization
- **JWT & Bcrypt** - Authentication
- **Pydantic** - Data validation

## 🔧 Installation

### Prerequisites
- Python 3.9+
- MySQL Server 8.0+
- pip (Python package manager)

### Setup Steps

1. **Clone/navigate to the backend directory:**
```bash
cd backend
```

2. **Create and activate virtual environment:**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Configure environment variables:**
Create a `.env` file in the backend directory:
```env
# Database Configuration
DATABASE_URL=mysql+mysqlconnector://root:your_password@localhost:3306/ai_data_analyst
DATABASE_HOST=localhost
DATABASE_USER=root
DATABASE_PASSWORD=your_password
DATABASE_NAME=ai_data_analyst

# JWT Configuration
SECRET_KEY=your-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key
AI_MODEL=gpt-3.5-turbo

# File Upload Configuration
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760
ALLOWED_EXTENSIONS=csv,xlsx,xls

# Server Configuration
SERVER_HOST=0.0.0.0
SERVER_PORT=8000
```

5. **Create MySQL database:**
```sql
CREATE DATABASE ai_data_analyst;
```

6. **Run the application:**
```bash
python main.py
```

The API will be available at: `http://localhost:8000`

## 📚 API Documentation

### Base URL
```
http://localhost:8000/api/v1
```

### Interactive Documentation
- Swagger UI: `http://localhost:8000/api/docs`
- ReDoc: `http://localhost:8000/api/redoc`

## 🔐 Authentication Endpoints

### Register User
```http
POST /auth/register
Content-Type: application/json

{
    "name": "John Doe",
    "email": "john@example.com",
    "password": "securepassword123"
}
```

### Login
```http
POST /auth/login
Content-Type: application/json

{
    "email": "john@example.com",
    "password": "securepassword123"
}

Response:
{
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "bearer",
    "user": {
        "id": 1,
        "name": "John Doe",
        "email": "john@example.com",
        "created_at": "2024-01-15T10:30:00"
    }
}
```

### Get Current User
```http
GET /auth/me
Authorization: Bearer {access_token}
```

## 📁 Dataset Endpoints

### Upload Dataset
```http
POST /datasets/upload
Authorization: Bearer {access_token}
Content-Type: multipart/form-data

Form Data:
- file: (CSV or Excel file)
- description: (optional)
```

### List User Datasets
```http
GET /datasets
Authorization: Bearer {access_token}
```

### Get Dataset Details
```http
GET /datasets/{dataset_id}
Authorization: Bearer {access_token}
```

### Delete Dataset
```http
DELETE /datasets/{dataset_id}
Authorization: Bearer {access_token}
```

## 🔍 Analysis Endpoints

### Get Summary Statistics
```http
GET /analyze/{dataset_id}/summary
Authorization: Bearer {access_token}
```

### Detect Missing Values
```http
GET /analyze/{dataset_id}/missing-values
Authorization: Bearer {access_token}
```

### Detect Duplicates
```http
GET /analyze/{dataset_id}/duplicates
Authorization: Bearer {access_token}
```

### Get Correlations
```http
GET /analyze/{dataset_id}/correlations?top_n=10
Authorization: Bearer {access_token}
```

### Clean Dataset
```http
POST /analyze/{dataset_id}/clean
Authorization: Bearer {access_token}
Content-Type: application/json

{
    "handle_missing": true,
    "remove_duplicates": true,
    "method": "mean"
}
```

## 📊 Visualization Endpoints

### Create Bar Chart
```http
POST /visualize/{dataset_id}/bar?x_column=Category&y_column=Values&title=Sales%20Report
Authorization: Bearer {access_token}
```

### Create Line Chart
```http
POST /visualize/{dataset_id}/line?x_column=Date&y_columns=Revenue&y_columns=Expenses&title=Trends
Authorization: Bearer {access_token}
```

### Create Pie Chart
```http
POST /visualize/{dataset_id}/pie?values_column=Amount&names_column=Category&title=Distribution
Authorization: Bearer {access_token}
```

### Create Histogram
```http
POST /visualize/{dataset_id}/histogram?column=Age&title=Age%20Distribution&nbins=30
Authorization: Bearer {access_token}
```

### Create Scatter Plot
```http
POST /visualize/{dataset_id}/scatter?x_column=X&y_column=Y&title=Relationship
Authorization: Bearer {access_token}
```

### Create Heatmap
```http
POST /visualize/{dataset_id}/heatmap?title=Correlation%20Matrix
Authorization: Bearer {access_token}
```

### List Visualizations
```http
GET /visualize/{dataset_id}/charts
Authorization: Bearer {access_token}
```

## 🤖 AI Assistant Endpoints

### Ask AI Assistant
```http
POST /ai/ask
Authorization: Bearer {access_token}
Content-Type: application/json

{
    "dataset_id": 1,
    "question": "What is the average value?",
    "use_ai_api": false
}
```

### Get Dataset Insights
```http
GET /ai/{dataset_id}/insights
Authorization: Bearer {access_token}
```

### Get AI Summary
```http
GET /ai/{dataset_id}/summary
Authorization: Bearer {access_token}
```

## 🧠 Prediction Endpoints

### Train Model
```http
POST /predict/train
Authorization: Bearer {access_token}
Content-Type: application/json

{
    "dataset_id": 1,
    "target_column": "Sales",
    "feature_columns": ["Age", "Income", "Experience"],
    "model_type": "linear_regression"
}
```

### List Models
```http
GET /predict/list/{dataset_id}
Authorization: Bearer {access_token}
```

### Make Single Prediction
```http
POST /predict/single
Authorization: Bearer {access_token}
Content-Type: application/json

{
    "model_id": 1,
    "features": {
        "Age": 30,
        "Income": 50000,
        "Experience": 5
    }
}
```

### Batch Predict
```http
POST /predict/batch/{dataset_id}?model_id=1
Authorization: Bearer {access_token}
```

### Evaluate Model
```http
POST /predict/evaluate/{dataset_id}?model_id=1&target_column=Sales
Authorization: Bearer {access_token}
```

## 📁 Project Structure

Current note: `models/` is the SQLAlchemy source package. Trained ML artifacts are stored separately in `trained_models/` so runtime files do not collide with importable source code. The browser UI is served from `static/`.

```
backend/
├── main.py                 # FastAPI application entry point
├── database.py            # Database configuration and session management
├── models/                # SQLAlchemy ORM source package
├── schemas.py             # Pydantic request/response schemas
├── auth.py                # Authentication utilities
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables
├── routers/              # API route handlers
│   ├── auth.py           # Authentication routes
│   ├── datasets.py       # Dataset management routes
│   ├── analysis.py       # Data analysis routes
│   ├── visualization.py  # Visualization routes
│   ├── ai_assistant.py   # AI assistant routes
│   └── prediction.py     # ML prediction routes
├── services/             # Business logic services
│   ├── file_service.py          # File upload/loading
│   ├── analysis_service.py      # Data analysis operations
│   ├── visualization_service.py # Chart generation
│   ├── ai_service.py            # AI assistant logic
│   └── prediction_service.py    # ML model training/prediction
├── uploads/              # User uploaded files (created at runtime)
├── visualizations/       # Generated charts (created at runtime)
└── trained_models/       # Trained ML models (created at runtime)
```

## 🔒 Security Features

- **JWT Authentication**: Secure token-based authentication
- **Password Hashing**: Bcrypt with salting for password security
- **CORS Protection**: Configurable CORS middleware
- **Input Validation**: Pydantic schemas for all inputs
- **SQL Injection Prevention**: SQLAlchemy ORM with parametrized queries
- **File Upload Validation**: File type and size restrictions

## 🚀 Deployment

### Production Checklist

1. **Update SECRET_KEY**: Change the JWT secret key
2. **Configure CORS**: Restrict CORS to specific origins
3. **Use Environment Variables**: Never hardcode credentials
4. **Enable HTTPS**: Use SSL/TLS certificates
5. **Database Security**: Use strong passwords, limit access
6. **File Upload Limits**: Implement rate limiting
7. **Logging**: Configure proper logging
8. **Error Handling**: Don't expose sensitive error details

### Using Gunicorn (Production Server)

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 main:app
```

## 📝 Usage Examples

### Complete Workflow Example

```bash
# 1. Register User
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Data Analyst",
    "email": "analyst@example.com",
    "password": "securepass123"
  }'

# 2. Login
TOKEN=$(curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "analyst@example.com",
    "password": "securepass123"
  }' | jq -r '.access_token')

# 3. Upload Dataset
curl -X POST "http://localhost:8000/api/v1/datasets/upload" \
  -H "Authorization: Bearer $TOKEN" \
  -F "file=@sales_data.csv"

# 4. Get Summary Statistics
curl -X GET "http://localhost:8000/api/v1/analyze/1/summary" \
  -H "Authorization: Bearer $TOKEN"

# 5. Create Visualization
curl -X POST "http://localhost:8000/api/v1/visualize/1/bar?x_column=Month&y_column=Revenue&title=Monthly%20Revenue" \
  -H "Authorization: Bearer $TOKEN"

# 6. Ask AI Assistant
curl -X POST "http://localhost:8000/api/v1/ai/ask" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "dataset_id": 1,
    "question": "What is the average revenue?",
    "use_ai_api": false
  }'

# 7. Train ML Model
curl -X POST "http://localhost:8000/api/v1/predict/train" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "dataset_id": 1,
    "target_column": "Revenue",
    "feature_columns": ["Month", "MarketingSpend", "Customers"],
    "model_type": "linear_regression"
  }'
```

## 🐛 Troubleshooting

### Database Connection Error
- Ensure MySQL is running
- Check DATABASE_URL in .env
- Verify username and password

### File Upload Issues
- Check `uploads/` directory exists
- Verify file type is supported (CSV, XLSX)
- Check MAX_FILE_SIZE in .env

### Model Training Failures
- Ensure target column exists
- Check feature columns are numeric
- Verify minimum data rows (>10)

## 📞 Support

For issues or questions:
1. Check the API documentation at `/api/docs`
2. Review error messages in response
3. Check application logs
4. Verify environment configuration

## 📄 License

MIT License - Feel free to use for personal and commercial projects

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:
1. Create a new branch for features
2. Add tests for new functionality
3. Update documentation
4. Submit pull request

---

**Built with ❤️ using FastAPI, SQLAlchemy, Pandas, and scikit-learn**

<!-- python -m uvicorn main:app --reload -->
