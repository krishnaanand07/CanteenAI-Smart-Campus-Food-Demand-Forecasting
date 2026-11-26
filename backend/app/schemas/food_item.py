from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class FoodItemBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    category: str = Field(..., min_length=2, max_length=50)  # breakfast, lunch, snacks, beverages
    description: Optional[str] = None
    unit_price: float = Field(..., gt=0)
    is_active: bool = True


class FoodItemCreate(FoodItemBase):
    pass


class FoodItemUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=255)
    category: Optional[str] = Field(None, min_length=2, max_length=50)
    description: Optional[str] = None
    unit_price: Optional[float] = Field(None, gt=0)
    is_active: Optional[bool] = None


class FoodItemResponse(FoodItemBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

