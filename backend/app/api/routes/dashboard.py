from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.schemas.dashboard import DashboardOverviewResponse
from app.schemas.sales import SalesAnalyticsResponse
from app.schemas.wastage import WastageAnalyticsResponse
from app.services.dashboard_service import dashboard_service
from app.services.sales_service import sales_service
from app.services.wastage_service import wastage_service

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/overview", response_model=DashboardOverviewResponse)
def get_dashboard_overview(db: Session = Depends(get_db)):
    """
    Calculate dynamic overview KPIs, daily sales trends, popular food items,
    and recent activity from actual relational database records.
    Returns valid zero-valued metrics when database has no sales yet.
    """
    return dashboard_service.get_overview(db)


@router.get("/sales-analytics", response_model=SalesAnalyticsResponse)
def get_dashboard_sales_analytics(db: Session = Depends(get_db)):
    """Retrieve summarized sales analytics for the dashboard."""
    return sales_service.get_analytics(db)


@router.get("/wastage-analytics", response_model=WastageAnalyticsResponse)
def get_dashboard_wastage_analytics(db: Session = Depends(get_db)):
    """Retrieve summarized food wastage analytics for the dashboard."""
    return wastage_service.get_analytics(db)

