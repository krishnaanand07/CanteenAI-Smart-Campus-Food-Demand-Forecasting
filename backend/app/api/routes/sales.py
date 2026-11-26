from datetime import date
from typing import List, Optional
from fastapi import APIRouter, Depends, status, Query, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.schemas.sales import (
    SaleCreate,
    SaleResponse,
    SaleBulkUploadResponse,
    SalesAnalyticsResponse,
)
from app.services.sales_service import sales_service
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/sales", tags=["Sales"])


@router.get("", response_model=List[SaleResponse])
def get_sales_records(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    food_item_id: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    """Retrieve historical sales records with pagination and date filters."""
    records, _ = sales_service.get_sales(
        db,
        skip=skip,
        limit=limit,
        start_date=start_date,
        end_date=end_date,
        food_item_id=food_item_id,
    )
    return [
        SaleResponse(
            id=r.id,
            food_item_id=r.food_item_id,
            food_item_name=r.food_item.name if r.food_item else None,
            quantity_sold=r.quantity_sold,
            unit_price=r.unit_price,
            total_amount=r.total_amount,
            sale_date=r.sale_date,
            timestamp=r.timestamp,
        )
        for r in records
    ]


@router.get("/analytics", response_model=SalesAnalyticsResponse)
def get_sales_analytics(
    start_date: Optional[date] = Query(None),
    end_date: Optional[date] = Query(None),
    db: Session = Depends(get_db),
):
    """Aggregate historical sales and compute revenue progression."""
    return sales_service.get_analytics(db, start_date=start_date, end_date=end_date)


@router.get("/{id}", response_model=SaleResponse)
def get_sale_by_id(id: int, db: Session = Depends(get_db)):
    """Retrieve details for a single sales transaction."""
    r = sales_service.get_by_id(db, id)
    return SaleResponse(
        id=r.id,
        food_item_id=r.food_item_id,
        food_item_name=r.food_item.name if r.food_item else None,
        quantity_sold=r.quantity_sold,
        unit_price=r.unit_price,
        total_amount=r.total_amount,
        sale_date=r.sale_date,
        timestamp=r.timestamp,
    )


@router.post("", response_model=SaleResponse, status_code=status.HTTP_201_CREATED)
def record_sale(
    sale_in: SaleCreate,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    """Log a point-of-sale transaction. Unit price and total are calculated on the server (Protected)."""
    r = sales_service.create_sale(db, sale_in)
    return SaleResponse(
        id=r.id,
        food_item_id=r.food_item_id,
        food_item_name=r.food_item.name if r.food_item else None,
        quantity_sold=r.quantity_sold,
        unit_price=r.unit_price,
        total_amount=r.total_amount,
        sale_date=r.sale_date,
        timestamp=r.timestamp,
    )


@router.post("/bulk-upload", response_model=SaleBulkUploadResponse)
async def bulk_upload_sales_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    """
    Import historical sales records from CSV file.
    Validates food items, parses dates, and returns row-level error reports (Protected).
    """
    if not file.filename.endswith(".csv"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file must be a comma-separated CSV (.csv).",
        )

    contents = await file.read()
    decoded = contents.decode("utf-8", errors="replace")
    return sales_service.bulk_upload_csv(db, decoded)

