# CanteenAI – Production Deployment Guide (Vercel & Render)

This guide covers deploying the three-tier **CanteenAI** platform:
1. **Managed PostgreSQL + FastAPI Backend + ML Inference** on **Render** ([render.yaml](file:///d:/Canteen%20Demand%20Forecast/render.yaml))
2. **React + Vite Frontend** on **Vercel** ([frontend/vercel.json](file:///d:/Canteen%20Demand%20Forecast/frontend/vercel.json))

---

## 1. Pre-Deployment Checklist

- Confirm `.gitignore` excludes `.env`, `node_modules/`, `*.db`, `__pycache__/`, `frontend/dist/`, and `ml/data/raw/*`.
- Confirm **no** real `.env` files, database files (`backend/canteen_ai.db`), private keys, or API secrets are committed.
- Confirm trained ML inference artifacts are present in `ml/artifacts/`:
  - `ml/artifacts/demand_model.joblib`
  - `ml/artifacts/evaluation_metrics.json`
  - `ml/artifacts/model_metadata.json`
- Confirm tests pass locally:
  - `pytest ml/tests -v`
  - `cd backend && pytest -v`
  - `cd frontend && npm run build`

---

## 2. Backend & Database Deployment (Render)

### Option A: Blueprint (`render.yaml`)
1. Push the repository to GitHub (after review).
2. In the Render Dashboard, choose **New → Blueprint** and select the repository.
3. Render provisions:
   - `canteenai-postgres` (Managed PostgreSQL database `canteen_ai`)
   - `canteenai-backend` (Python Web Service)
4. Verify the Render build and start commands (already defined in `render.yaml`):
   - **Build Command**:
     ```bash
     pip install -r backend/requirements.txt -r ml/requirements-inference.txt
     ```
   - **Start Command**:
     ```bash
     cd backend && alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port $PORT
     ```
   - **Health Check Path**: `/api/health`

### Required Backend Environment Variables
| Variable | Value / Source | Notes |
| :--- | :--- | :--- |
| `ENVIRONMENT` | `production` | Enforces production security validation (`SECRET_KEY` cannot remain dev default) |
| `SECRET_KEY` | Random 64-char hex (`generateValue: true`) | Required for JWT signing; never commit to Git |
| `DATABASE_URL` | Managed PostgreSQL connection string | `postgres://` is normalized to `postgresql://` automatically |
| `BACKEND_CORS_ORIGINS` | `["https://<your-vercel-app>.vercel.app"]` | Set after Vercel domain is created |
| `CANTEEN_SAFETY_BUFFER_RATE` | `0.08` | Configurable 8% kitchen preparation buffer |
| `LOG_LEVEL` | `INFO` | Structured API logging |

### Initial Seed (Optional, First Empty Production DB Only)
Once migrations complete (`alembic upgrade head`), run `python scripts/seed_data.py` inside the Render Shell **only** if you want to seed the initial 8 menu items and default admin account (`admin@canteenai.campus.edu`). Change the default admin password immediately after first login.

---

## 3. Frontend Deployment (Vercel)

1. In Vercel, click **Add New → Project** and import the GitHub repository.
2. Set **Root Directory** to `frontend`.
3. Vercel automatically reads [frontend/vercel.json](file:///d:/Canteen%20Demand%20Forecast/frontend/vercel.json):
   - **Framework Preset**: `Vite`
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
   - **SPA Rewrites**: Routes all paths (`/(.*)`) to `/index.html`
   - **Security Headers**: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`

### Required Frontend Environment Variables
| Variable | Example Value | Notes |
| :--- | :--- | :--- |
| `VITE_API_BASE_URL` | `https://<your-render-service>.onrender.com/api/v1` | Must point to the live Render HTTPS backend URL |
| `VITE_ENABLE_MOCK_DATA` | `false` | Disables offline demo fallback in production |
| `VITE_APP_NAME` | `CanteenAI` | Application display name |

4. Deploy on Vercel, copy the assigned `https://<your-vercel-app>.vercel.app` origin, and add it to `BACKEND_CORS_ORIGINS` on Render (then redeploy/restart Render service if prompted).

---

## 4. Post-Deployment Verification

After both services are live:
1. `GET https://<render-url>/health` and `GET https://<render-url>/api/health` → expect HTTP `200` with `"database": "connected"` and `"ml_model": "ready"`.
2. `GET https://<render-url>/docs` → Swagger UI loads cleanly.
3. Open `https://<vercel-url>/` → Landing page loads with zero console errors.
4. Register / Sign In via `/signup` or `/login` → redirects to `/dashboard`.
5. Test `/dashboard/forecast` (daily & weekly ML prediction) and `/dashboard/performance` (evaluation metrics scorecard).
