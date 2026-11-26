from fastapi import APIRouter
from app.api.routes import (
    auth,
    food_items,
    sales,
    inventory,
    wastage,
    dashboard,
    forecast,
    evaluation,
)

api_router = APIRouter()

# Core routes under /api
api_router.include_router(auth.router)
api_router.include_router(food_items.router)
api_router.include_router(sales.router)
api_router.include_router(inventory.router)
api_router.include_router(wastage.router)
api_router.include_router(dashboard.router)
api_router.include_router(forecast.router)
api_router.include_router(evaluation.router)

# Frontend alias routes (matching frontend services)
items_alias_router = APIRouter(prefix="/items", tags=["Food Items (Alias)"])
items_alias_router.add_api_route("", food_items.get_food_items, methods=["GET"])
items_alias_router.add_api_route("/{id}", food_items.get_food_item_by_id, methods=["GET"])
api_router.include_router(items_alias_router)

models_eval_alias = APIRouter(prefix="/models", tags=["Model Evaluation (Alias)"])
models_eval_alias.add_api_route("/evaluation", evaluation.get_model_evaluation_metrics, methods=["GET"])
api_router.include_router(models_eval_alias)

analytics_alias = APIRouter(prefix="/analytics", tags=["Analytics (Alias)"])
analytics_alias.add_api_route("/sales", sales.get_sales_analytics, methods=["GET"])
analytics_alias.add_api_route("/wastage", wastage.get_wastage_analytics, methods=["GET"])
api_router.include_router(analytics_alias)

