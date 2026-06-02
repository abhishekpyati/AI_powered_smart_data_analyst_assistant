# Quick Reference Guide

## 🚀 Getting Started in 5 Minutes

### 1. Install Dependencies (1 min)
```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Database (2 min)
```bash
# Copy and edit .env
copy .env.example .env

# Edit .env with your MySQL credentials:
# DATABASE_USER=root
# DATABASE_PASSWORD=your_password
# DATABASE_NAME=ai_data_analyst

# Create database
mysql -u root -p
> CREATE DATABASE ai_data_analyst;
> EXIT;
```

### 3. Start Server (1 min)
```bash
python main.py
```

### 4. Visit Documentation (1 min)
Open: http://localhost:8000/api/docs

## 📌 Most Common Use Cases

### Use Case 1: Upload and Analyze Dataset
```bash
# 1. Register/Login (get token)
# 2. Upload file
curl -X POST http://localhost:8000/api/v1/datasets/upload \
  -H "Authorization: Bearer TOKEN" \
  -F "file=@data.csv"

# 3. Get summary
curl -X GET http://localhost:8000/api/v1/analyze/1/summary \
  -H "Authorization: Bearer TOKEN"
```

### Use Case 2: Create Visualization
```bash
# Create bar chart
curl -X POST http://localhost:8000/api/v1/visualize/1/bar \
  -H "Authorization: Bearer TOKEN" \
  -d "{\"x_column\": \"Category\", \"y_column\": \"Value\"}"
```

### Use Case 3: Train ML Model
```bash
# Train regression
curl -X POST http://localhost:8000/api/v1/predict/train \
  -H "Authorization: Bearer TOKEN" \
  -d "{\"dataset_id\": 1, \"target_column\": \"Price\", ...}"

# Make prediction
curl -X POST http://localhost:8000/api/v1/predict/single \
  -H "Authorization: Bearer TOKEN" \
  -d "{\"model_id\": 1, \"features\": {...}}"
```

## 🔑 Key Endpoints

| Action | Endpoint |
|--------|----------|
| Register | `POST /auth/register` |
| Login | `POST /auth/login` |
| Upload File | `POST /datasets/upload` |
| Get Data Summary | `GET /analyze/{id}/summary` |
| Create Chart | `POST /visualize/{id}/bar` |
| Ask AI | `POST /ai/ask` |
| Train Model | `POST /predict/train` |

## 🔐 Authentication

All requests (except login/register) need this header:
```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

Get token by logging in:
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "password"}'
```

## 📂 Project Structure (What You Need to Know)

```
backend/
├── main.py              ← Start here (FastAPI app)
├── routers/             ← API endpoints by feature
├── services/            ← Business logic
├── models/              ← Database table source package
├── schemas.py           ← Input/output validation
├── auth.py              ← Authentication
├── database.py          ← Database connection
└── requirements.txt     ← Dependencies
```

## ✅ Checklist

- [ ] Python 3.9+ installed
- [ ] MySQL installed and running
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file created with database credentials
- [ ] Database created (`CREATE DATABASE ai_data_analyst`)
- [ ] Server started (`python main.py`)
- [ ] Can access http://localhost:8000/api/docs

## 🆘 Common Problems

| Problem | Solution |
|---------|----------|
| Can't connect to MySQL | Check DATABASE_URL in .env, ensure MySQL is running |
| Port 8000 already in use | Change SERVER_PORT in .env |
| Module not found | Run `pip install -r requirements.txt` again |
| File upload fails | Check uploads/ directory exists |
| Authentication error | Check Bearer token is correct |

## 📚 Documentation Files

- `README.md` - Full documentation
- `SETUP_GUIDE.md` - Detailed setup steps
- `IMPLEMENTATION_SUMMARY.md` - Project overview
- `/api/docs` - Interactive API documentation

## 🎯 What Each Module Does

| Module | Function |
|--------|----------|
| `auth.py` | JWT tokens, password hashing |
| `file_service.py` | Upload, store, load files |
| `analysis_service.py` | Statistics, cleaning, correlations |
| `visualization_service.py` | Generate charts |
| `ai_service.py` | Natural language queries, AI |
| `prediction_service.py` | Train models, make predictions |

## 💡 Pro Tips

1. **Test API Easily**: Use http://localhost:8000/api/docs - interactive testing
2. **View Logs**: Check console output while server runs
3. **Test Everything**: Run `python test_api.py` for automated tests
4. **Database**: Access MySQL Workbench to view tables directly
5. **Charts**: Generated visualizations are in `visualizations/` folder

## 🚀 Next Steps

1. Start the server
2. Register a user via API docs
3. Upload a CSV file
4. Run analysis
5. Generate charts
6. Try AI assistant
7. Train a model
8. Make predictions

## 📞 Getting Help

1. Check the error message in console
2. Review `README.md` for detailed docs
3. Check `SETUP_GUIDE.md` for setup issues
4. Review function docstrings in code
5. Visit http://localhost:8000/api/docs for API docs

---

**Built with FastAPI | Ready for Production | Fully Documented**
