# AI Powered Data Analyst

This repository contains a Python-based FastAPI backend for AI-enhanced data analysis, visualization, dataset management, and prediction services.

## Overview

- The active application is the backend service in `backend/`.
- A standalone frontend is not implemented yet; the UI is served from `backend/static/`.
- `frontend/README.md` is a placeholder for a future separate frontend project.

## Project Structure

```text
AI_powered_data_analyst/
├── backend/                    # Main FastAPI service and active application
│   ├── main.py                 # FastAPI app entry point
│   ├── auth.py                 # Authentication helpers
│   ├── config.py               # Environment-driven configuration
│   ├── database.py             # SQLAlchemy engine/session setup
│   ├── schemas.py              # Pydantic schemas
│   ├── models/                 # SQLAlchemy models
│   ├── routers/                # API route modules
│   ├── services/               # Business logic services
│   ├── static/                 # Served UI and static assets
│   ├── uploads/                # Runtime uploaded datasets
│   ├── visualizations/         # Generated chart/visualization files
│   └── trained_models/         # Runtime ML artifacts
└── frontend/                   # Placeholder for future standalone frontend
    └── README.md
```

## What is included

- Dataset upload and management
- Data analysis and AI insights
- Automatic and custom chart generation
- Authentication with JWT
- Machine learning prediction support
- Static dashboard served by FastAPI

## Getting Started

### 1. Install dependencies

```powershell
cd backend
pip install -r requirements.txt
```

### 2. Configure environment variables

Create `backend/.env` with your database, JWT, and OpenAI settings. Example values are documented in `backend/README.md`.

### 3. Start the backend

```powershell
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

### 4. Open the dashboard

```text
http://127.0.0.1:8000/static/dashboard.html
```

## Documentation

- See `backend/README.md` for full backend installation instructions, API usage, authentication, and feature details.
- See `frontend/README.md` for notes about the current frontend placeholder status.

## Notes

- The main app is currently backend-first.
- `frontend/` does not contain an active app yet.
- `backend/static/` is the current user interface source.
