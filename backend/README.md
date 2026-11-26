# CanteenAI – Backend API Service

FastAPI-powered RESTful API backend service for the **CanteenAI – Smart Campus Food Demand Forecasting** platform.

## Technology Stack

- **Framework:** FastAPI (0.111.0) with Python 3.11+
- **ASGI Server:** Uvicorn
- **ORM & Database:** SQLAlchemy 2.x with Alembic migrations
- **Databases Supported:** SQLite (local development) & PostgreSQL (production)
- **Data Validation & Settings:** Pydantic v2 & Pydantic-Settings
- **Security & Auth:** JWT tokens (`python-jose`) and `bcrypt` password hashing
- **Testing:** Pytest with an in-memory test database

## Project Architecture

```text
backend/
├── app/
│   ├── main.py                  # Application entrypoint & CORS middleware
│   ├── core/
│   │   ├── config.py            # Environment settings (Pydantic-Settings)
│   │   ├── security.py          # Bcrypt hashing & JWT token generation
│   │   └── dependencies.py      # Database session & Bearer token auth dependencies
│   ├── database/
│   │   ├── session.py           # Database engine & sessionmaker
│   │   └── base.py              # DeclarativeBase for models
│   ├── models/                  # SQLAlchemy ORM models
│   │   ├── user.py              # Users table
│   │   ├── food_item.py         # Food items catalog
│   │   ├── sales.py             # Point-of-sale transaction logs
│   │   ├── inventory.py         # Current stock levels
│   │   ├── wastage.py           # Recorded and estimated food surplus
│   │   └── forecast.py          # Historical forecast predictions
│   ├── schemas/                 # Pydantic request & response schemas
│   │   ├── user.py
│   │   ├── food_item.py
│   │   ├── sales.py
│   │   ├── inventory.py
│   │   ├── wastage.py
│   │   ├── forecast.py
│   │   └── dashboard.py
│   ├── services/                # Business logic & aggregation services
│   │   ├── auth_service.py
│   │   ├── food_item_service.py
│   │   ├── sales_service.py
│   │   ├── inventory_service.py
│   │   ├── wastage_service.py
│   │   ├── dashboard_service.py
│   │   └── forecast_service.py
│   └── api/
│       └── routes/              # RESTful API route modules
│           ├── auth.py
│           ├── food_items.py
│           ├── sales.py
│           ├── inventory.py
│           ├── wastage.py
│           ├── dashboard.py
│           ├── forecast.py
│           └── evaluation.py
├── alembic/                     # Database migration versions
├── scripts/
│   └── seed_data.py             # Safe, idempotent campus seed data script
├── tests/                       # Automated Pytest suite (24 tests)
├── requirements.txt
├── .env.example
├── alembic.ini
└── README.md
```

## Quick Start & Installation

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment Variables
Copy `.env.example` to `.env`:
```bash
cp .env.example .env
```

### 3. Run Database Migrations
```bash
alembic upgrade head
```

### 4. Seed Standard Campus Food Items
```bash
python scripts/seed_data.py
```
*Seeds default food items (Veg Thali, Masala Dosa, etc.) and an initial administrator account (`admin@canteenai.campus.edu` / `Admin@12345`).*

### 5. Start Development Server
```bash
uvicorn app.main:app --reload --port 8000
```
Interactive Swagger API documentation is available at: `http://localhost:8000/docs`

## API Endpoints

### System
- `GET /health` & `GET /api/health` - Service health status

### Authentication (`/api/auth`)
- `POST /api/auth/register` (alias `/signup`) - Create new campus admin account
- `POST /api/auth/login` - Authenticate & obtain JWT Bearer token
- `GET /api/auth/me` - Current user profile (Protected)

### Food Items (`/api/food-items` and `/api/items`)
- `GET /api/food-items` - List all food items (supports `?active_only=true`)
- `GET /api/food-items/{id}` - Get item by ID
- `POST /api/food-items` - Add food item (Protected)
- `PUT /api/food-items/{id}` - Update food item (Protected)
- `DELETE /api/food-items/{id}` - Delete food item (Protected)

### Sales (`/api/sales`)
- `GET /api/sales` - List sales (supports pagination & date filtering)
- `GET /api/sales/{id}` - Get sale detail
- `POST /api/sales` - Log POS sale (auto-calculates total amount) (Protected)
- `POST /api/sales/bulk-upload` - Upload sales CSV with row-level validation (Protected)
- `GET /api/sales/analytics` (alias `/api/analytics/sales`) - Aggregated revenue trends

### Inventory (`/api/inventory`)
- `GET /api/inventory` - Get all current stock levels
- `POST /api/inventory` - Set inventory stock level (Protected)
- `PUT /api/inventory/{food_item_id}` - Update stock quantity (Protected)

### Wastage (`/api/wastage`)
- `GET /api/wastage` - List recorded and estimated wastage entries
- `POST /api/wastage` - Log plate returns or kitchen surplus (Protected)
- `GET /api/wastage/analytics` (alias `/api/analytics/wastage`) - Wastage analytics & item rankings

### Dashboard (`/api/dashboard`)
- `GET /api/dashboard/overview` - Live computed KPIs, daily sales trend, popular item rankings, and recent sales flow
- `GET /api/dashboard/sales-analytics` - Sales summary
- `GET /api/dashboard/wastage-analytics` - Wastage summary

### Demand Forecasting (`/api/forecast`)
- `POST /api/forecast/generate` - Forecast endpoint (Returns HTTP 503 Model Not Ready until Phase 6; supports `?preview=true` for baseline preview)
- `GET /api/forecast/history` - Historical forecast runs
- `GET /api/forecast/{id}` - Specific forecast record

### Model Evaluation (`/api/evaluation` and `/api/models/evaluation`)
- `GET /api/evaluation/metrics` - Authentic uncalculated scorecard (MAE: null, RMSE: null, MAPE: null until Phase 6 training)

## Running Automated Tests

Run the full isolated test suite:
```bash
pytest -v
```
All 24 test cases run against an isolated in-memory SQLite database.
