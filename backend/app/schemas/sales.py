from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class SaleCreate(BaseModel):
    food_item_id: int
    quantity_sold: int = Field(..., gt=0)
    sale_date: Optional[date] = None  # Defaults to today if not provided


class SaleResponse(BaseModel):
    id: int
    food_item_id: int
    food_item_name: Optional[str] = None
    quantity_sold: int
    unit_price: float
    total_amount: float
    sale_date: date
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)


class BulkUploadRowError(BaseModel):
    row_index: int
    error: str


class SaleBulkUploadResponse(BaseModel):
    total_processed: int
    successful_count: int
    failed_count: int
    errors: List[BulkUploadRowError] = []


class DailySalesAnalyticsPoint(BaseModel):
    date: str
    day: str
    revenue: float
    orders: int


class SalesByItemPoint(BaseModel):
    itemName: str
    category: str
    unitsSold: int
    revenue: float


class ActualVsPredictedPoint(BaseModel):
    date: str
    label: str
    actualDemand: float
    predictedDemand: float


class RecentSaleTableRow(BaseModel):
    date: str
    item: str
    category: str
    units: int
    revenue: float


class SalesAnalyticsResponse(BaseModel):
    total_revenue: float
    total_units_sold: int
    date_range_start: Optional[date] = None
    date_range_end: Optional[date] = None
    historical_trend: List[DailySalesAnalyticsPoint] = []
    sales_by_item: List[SalesByItemPoint] = []
    actual_vs_predicted: List[ActualVsPredictedPoint] = []
    recent_sales: List[RecentSaleTableRow] = []

