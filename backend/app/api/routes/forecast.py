from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.schemas.forecast import (
    ForecastGenerateRequest,
    ForecastResultResponse,
    ForecastHistoryResponse,
)
from app.services.forecast_service import forecast_service

router = APIRouter(prefix="/forecast", tags=["Demand Forecasting"])


@router.post("", response_model=ForecastResultResponse)
@router.post("/generate", response_model=ForecastResultResponse)
def generate_forecast(
    req: ForecastGenerateRequest,
    preview: bool = Query(
        False,
        description="Set to true for baseline simulation preview.",
    ),
    db: Session = Depends(get_db),
):
    """
    Generate demand forecast and recommended kitchen preparation targets using
    the trained Phase 6 ML pipeline (returns HTTP 503 if model artifacts are unavailable).
    """
    return forecast_service.generate_forecast(db, req, allow_baseline_preview=preview)


@router.get("/history", response_model=List[ForecastHistoryResponse])
def get_forecast_history(
    food_item_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    """Retrieve historical forecast runs recorded in the database."""
    records = forecast_service.get_history(db, food_item_id=food_item_id)
    return [
        ForecastHistoryResponse(
            id=r.id,
            food_item_id=r.food_item_id,
            food_item_name=r.food_item.name if r.food_item else None,
            forecast_date=r.forecast_date,
            forecast_horizon=r.forecast_horizon,
            predicted_quantity=r.predicted_quantity,
            recommended_prep_quantity=r.recommended_prep_quantity,
            model_identifier=r.model_identifier,
            created_at=r.created_at,
        )
        for r in records
    ]


@router.get("/{id}", response_model=ForecastHistoryResponse)
def get_forecast_by_id(id: int, db: Session = Depends(get_db)):
    """Retrieve a specific forecast run by ID."""
    r = forecast_service.get_by_id(db, id)
    return ForecastHistoryResponse(
        id=r.id,
        food_item_id=r.food_item_id,
        food_item_name=r.food_item.name if r.food_item else None,
        forecast_date=r.forecast_date,
        forecast_horizon=r.forecast_horizon,
        predicted_quantity=r.predicted_quantity,
        recommended_prep_quantity=r.recommended_prep_quantity,
        model_identifier=r.model_identifier,
        created_at=r.created_at,
    )
