# CanteenAI – Smart Campus Food Demand Forecasting

An end-to-end full-stack machine learning application designed to predict campus canteen meal demand, recommend daily kitchen preparation quantities with an 8% operational safety buffer, and track historical sales and food wastage.

> **Data & Validation Disclosure**: Because the local database currently contains **0** historical `sales_records` rows, the Phase 6 ML training and evaluation metrics reported below were computed on a **clearly labeled synthetic campus canteen dataset** (`ml/data/sample/synthetic_canteen_sales.csv`, `is_synthetic=True`). They validate pipeline engineering and API integration rather than real-world campus POS accuracy.

---

## Key Features

- **Protected Admin Authentication**: JWT-based signup, login, session verification (`/api/v1/auth/me`), logout, and protected frontend dashboard routes (`ProtectedRoute`) using bcrypt password hashing.
- **3-Page Operational Dashboard**:
  1. **Overview**: Live KPIs (Total Sales, Total Orders, Average Order Value, Estimated Food Wastage), daily revenue trend, demand by food item, popular items, recent transactions, and rule-based operational insights derived strictly from database records.
  2. **AI Demand Forecast**: Item-level `daily` (with category-weighted hourly shift breakdown) and `weekly` (7-day recursive rollout) demand predictions paired with a separate configurable 8% preparation safety buffer and persisted in `forecast_history`.
  3. **Sales & Performance**: Date-range-filtered sales analytics, Actual vs. Predicted demand comparison, recorded vs. estimated wastage tracking, and authentic ML holdout test evaluation metrics (`MAE`, `RMSE`, `MAPE`, `WAPE`).
- **Leakage-Free ML Pipeline**: Chronological Train / Validation / Holdout Test splitting, 3-fold expanding-window cross-validation, causal lag/rolling features (`shift(1)`), zero-safe MAPE handling (`y_true > 0`), and automated model comparison across baselines and tree ensembles (`xgboost` selected).

---

## Technology Stack

| Layer | Technology |
| :--- | :--- |
| **Frontend** | React 18, TypeScript, Vite 6, Tailwind CSS, React Router v6, Lucide Icons |
| **Backend** | FastAPI 0.111, Uvicorn, SQLAlchemy 2.x, Alembic, Pydantic v2, `python-jose`, `bcrypt` |
| **Database** | SQLite (`canteen_ai.db` for local dev) / PostgreSQL (`psycopg2-binary` for production) |
| **Machine Learning** | Python 3.13, `pandas`, `numpy`, `scikit-learn`, `xgboost`, `lightgbm`, `joblib`, `matplotlib`, `seaborn` |
| **Testing** | `pytest` (ML + Backend API/E2E), `tsc` + Vite production build, live browser verification |

---

## System Architecture

```text
┌───────────────────────────┐        HTTPS / JSON + Bearer JWT        ┌───────────────────────────────┐
│   React + Vite Frontend   │  ────────────────────────────────────▶  │       FastAPI Backend API       │
│  (Vercel / localhost:3000)│                                         │   (Render / localhost:8000)   │
│  - Landing, Login, Signup │  ◀────────────────────────────────────  │  - Auth, Items, Sales, Stock  │
│  - Overview / Forecast /  │                                         │  - Wastage, Dashboard, Eval   │
│    Sales & Performance    │                                         │  - Cached DemandPredictor     │
└───────────────────────────┘                                         └───────────────┬───────────────┘
                                                                                      │
                                                      ┌───────────────────────────────┴───────────────┐
                                                      ▼                                               ▼
                                      ┌───────────────────────────────┐               ┌───────────────────────────────┐
                                      │   SQLite / Managed Postgres   │               │    ML Artifacts & Pipeline    │
                                      │  users, food_items, sales,    │               │  ml/artifacts/demand_model    │
                                      │  inventory, wastage, forecast │               │  evaluation_metrics.json      │
                                      └───────────────────────────────┘               └───────────────────────────────┘
```

---

## Project Folder Structure

```text
Canteen Demand Forecast/
├── backend/
│   ├── alembic/                 # Database schema migrations
│   ├── app/
│   │   ├── api/routes/          # auth, food_items, sales, inventory, wastage, dashboard, forecast, evaluation
│   │   ├── core/                # config, security (bcrypt/JWT), auth dependencies
│   │   ├── database/            # SQLAlchemy engine, session, Base
│   │   ├── models/              # ORM models (6 tables)
│   │   ├── schemas/             # Pydantic request/response contracts
│   │   └── services/            # Business logic + ML predictor integration
│   ├── scripts/seed_data.py     # Idempotent seed for catalog items & admin user
│   ├── tests/                   # Backend & E2E Pytest suite (28 tests)
│   ├── .env.example
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/          # UI primitives, charts, layout (Sidebar, TopNav), ProtectedRoute
│   │   ├── context/             # AuthContext (sessionStorage token + /auth/me validation)
│   │   ├── pages/               # Landing, Login, Signup, dashboard/{Overview,Forecast,Performance}
│   │   └── services/            # api.ts, authService.ts, dashboardService.ts
│   ├── .env.example
│   ├── vercel.json
│   └── package.json
├── ml/
│   ├── artifacts/               # Serialized demand_model.joblib, model_metadata.json, evaluation_metrics.json
│   ├── data/                    # raw/, processed/, sample/synthetic_canteen_sales.csv
│   ├── notebooks/               # exploratory_data_analysis.ipynb
│   ├── reports/                 # validation_report.json, eda_summary.json, EDA & test plots
│   ├── src/                     # data/, preprocessing/, features/, models/, training/, evaluation/, prediction/, utils/
│   ├── tests/                   # ML unit & pipeline tests (8 tests)
│   ├── config.yaml
│   ├── requirements.txt
│   └── README.md
├── render.yaml                  # Render Blueprint (FastAPI + Managed PostgreSQL)
├── .gitignore
└── README.md
```

---

## Local Setup & Startup Instructions

### 1. Prerequisites
- Python 3.11+ (`3.13.7` verified)
- Node.js 18+ & npm

### 2. Environment Configuration
```bash
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```
*(In `backend/.env`, set a strong random `SECRET_KEY` before production deployment.)*

### 3. Install Dependencies
```bash
pip install -r backend/requirements.txt -r ml/requirements.txt
cd frontend && npm install && cd ..
```

### 4. Database Migration & Initial Seed
```bash
cd backend
alembic upgrade head
python scripts/seed_data.py
```
This creates all 6 relational tables, seeds the 8 campus food items, and creates the initial admin account (`admin@canteenai.campus.edu` / `Admin@12345`).

### 5. Train & Evaluate ML Pipeline (Optional if using pre-generated `ml/artifacts/`)
From the repository root:
```bash
python -m ml.src.training.train
```

### 6. Start Backend & Frontend Servers
```bash
# Terminal 1 – Backend (http://localhost:8000, Swagger at /docs)
cd backend
uvicorn app.main:app --reload --port 8000

# Terminal 2 – Frontend (http://localhost:3000)
cd frontend
npm run dev
```

---

## ML Methodology & Actual Evaluation Results (Synthetic Dataset)

- **Dataset**: `ml/data/sample/synthetic_canteen_sales.csv` (`2026-05-01` to `2026-11-25`, 209 days, 8 items, `is_synthetic=True`).
- **Chronological Splits** (no random splitting):
  - Train: `2026-05-15` to `2026-09-27` (1,088 rows)
  - Validation: `2026-09-28` to `2026-10-26` (232 rows) + 3-fold expanding CV on Train+Val
  - Untouched Holdout Test: `2026-10-27` to `2026-11-25` (240 rows)
- **Selected Model**: `xgboost` (`v1.0.0`), chosen via lowest validation RMSE (`95.7812`) and lowest 3-fold CV RMSE (`63.2291`) ahead of `gradient_boosting` (`99.2029`), `random_forest` (`111.7460`), `lightgbm` (`112.4474`), `moving_average_7d` (`134.4098`), and `naive_seasonal_lag7` (`140.7788`).
- **Holdout Test Performance** (`xgboost` refitted on Train+Val):
  - **1-Step-Ahead**: `MAE = 20.8833`, `RMSE = 29.8690`, `MAPE = 9.7749%` (48 zero-demand days excluded via `y_true > 0` policy), `WAPE = 10.4173%`
  - **7-Day Recursive Rollout**: `MAE = 19.7809`, `RMSE = 26.9983`, `MAPE = 9.5783%`, `WAPE = 9.3173%`

---

## API Documentation

Interactive OpenAPI docs are served at `GET /docs` and `GET /redoc`. Primary endpoints under `/api` and `/api/v1`:
- **Health**: `GET /health`, `GET /api/health`, `GET /api/v1/health` (verifies DB `SELECT 1` & ML artifact readiness)
- **Auth**: `POST /auth/register`, `POST /auth/login`, `GET /auth/me`, `POST /auth/logout`
- **Catalog**: `GET /food-items` (alias `/items`), `POST /food-items`, `PUT /food-items/{id}`, `DELETE /food-items/{id}`
- **Sales**: `GET /sales`, `POST /sales`, `POST /sales/bulk-upload`, `GET /sales/analytics` (alias `/analytics/sales`)
- **Inventory & Wastage**: `GET/POST/PUT /inventory`, `GET/POST /wastage`, `GET /wastage/analytics` (alias `/analytics/wastage`)
- **Dashboard**: `GET /dashboard/overview`, `GET /dashboard/sales-analytics`, `GET /dashboard/wastage-analytics`
- **Forecast & Evaluation**: `POST /forecast/generate` (alias `POST /forecast`), `GET /forecast/history`, `GET /evaluation/metrics` (alias `/models/evaluation`)

---

## Testing Instructions

```bash
# 1. ML Pipeline Unit & Integration Tests
pytest ml/tests -v

# 2. Backend & End-to-End API Tests
cd backend && pytest -v

# 3. Frontend TypeScript Check & Production Build
cd frontend && npm run build
```

---

## Deployment Architecture

See [DEPLOYMENT.md](file:///d:/Canteen%20Demand%20Forecast/DEPLOYMENT.md) for the complete step-by-step Vercel + Render + Managed PostgreSQL deployment guide.

- **Frontend (Vercel)** via [frontend/vercel.json](file:///d:/Canteen%20Demand%20Forecast/frontend/vercel.json):
  - Build: `npm run build`, Output: `dist`, SPA rewrite to `/index.html`, security headers included.
  - Required env vars: `VITE_API_BASE_URL=https://<render-backend-domain>/api/v1`, `VITE_ENABLE_MOCK_DATA=false`.
- **Backend + Managed PostgreSQL (Render)** via [render.yaml](file:///d:/Canteen%20Demand%20Forecast/render.yaml):
  - Build: `pip install -r backend/requirements.txt -r ml/requirements.txt`
  - Start: `cd backend && alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
  - Health Check: `/api/health`
  - Required env vars: `DATABASE_URL`, `SECRET_KEY`, `ENVIRONMENT=production`, `BACKEND_CORS_ORIGINS=["https://<vercel-domain>"]`, `CANTEEN_SAFETY_BUFFER_RATE=0.08`.

---

## Known Limitations

1. **Synthetic Training Data**: Model weights and holdout metrics are based on synthetic campus sales data until real operational POS records accumulate in `sales_records`.
2. **Cold-Start New Menu Items**: Items not in the trained catalog require at least 14 days of recorded history (or pipeline retraining) before forecasts can be generated (returns HTTP `422`).
3. **Daily Granularity in DB**: `sales_records` stores daily aggregates (`sale_date`), so `daily` hourly shift breakdowns distribute daily predictions via category-level meal-period weights.
4. **Password Reset Mailer**: The "Forgot password" modal registers reset interest client-side; SMTP email dispatch is outside the current scope.
