from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.schemas.wastage import (
    WastageCreate,
    WastageResponse,
    WastageAnalyticsResponse,
)
from app.services.wastage_service import wastage_service
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/wastage", tags=["Wastage"])


@router.get("", response_model=List[WastageResponse])
def get_wastage_records(
    wastage_type: Optional[str] = Query(None, pattern="^(recorded|estimated)$"),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db),
):
    """Retrieve wastage logs, keeping recorded and estimated wastage distinct."""
    records = wastage_service.get_all(
        db, wastage_type=wastage_type, start_date=start_date, end_date=end_date
    )
    return [
        WastageResponse(
            id=r.id,
            food_item_id=r.food_item_id,
            food_item_name=r.food_item.name if r.food_item else None,
            quantity_wasted=r.quantity_wasted,
            wastage_date=r.wastage_date,
            wastage_type=r.wastage_type,
            notes=r.notes,
            created_at=r.created_at,
        )
        for r in records
    ]


@router.get("/analytics", response_model=WastageAnalyticsResponse)
def get_wastage_analytics(db: Session = Depends(get_db)):
    """Aggregate wastage statistics, item rankings, and comparison metrics."""
    return wastage_service.get_analytics(db)


@router.post("", response_model=WastageResponse, status_code=status.HTTP_201_CREATED)
def log_wastage(
    wastage_in: WastageCreate,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    """Log actual plate surplus or estimated cooking variance (Protected)."""
    r = wastage_service.log_wastage(db, wastage_in)
    return WastageResponse(
        id=r.id,
        food_item_id=r.food_item_id,
        food_item_name=r.food_item.name if r.food_item else None,
        quantity_wasted=r.quantity_wasted,
        wastage_date=r.wastage_date,
        wastage_type=r.wastage_type,
        notes=r.notes,
        created_at=r.created_at,
    )

