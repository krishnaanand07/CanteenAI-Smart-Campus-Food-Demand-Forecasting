from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, Field, ConfigDict


class WastageCreate(BaseModel):
    food_item_id: int
    quantity_wasted: float = Field(..., gt=0)
    wastage_date: date
    wastage_type: str = Field(..., pattern="^(recorded|estimated)$")
    notes: Optional[str] = None


class WastageResponse(BaseModel):
    id: int
    food_item_id: int
    food_item_name: Optional[str] = None
    quantity_wasted: float
    wastage_date: date
    wastage_type: str
    notes: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class WastageTrendPoint(BaseModel):
    date: str
    label: str
    estimatedWastage: float
    recordedWastage: float


class FoodItemWastageSummary(BaseModel):
    itemName: Optional[str] = None
    category: str
    wastedServings: float
    wastageRate: float
    status: str


class WastageAnalyticsResponse(BaseModel):
    total_recorded_portions: float
    total_estimated_portions: float
    trend: List[WastageTrendPoint] = []
    item_wastage: List[dict] = []
