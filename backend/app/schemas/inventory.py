from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class InventoryBase(BaseModel):
    food_item_id: int
    available_quantity: float = Field(..., ge=0)
    unit: str = "servings"


class InventoryCreate(InventoryBase):
    pass


class InventoryUpdate(BaseModel):
    available_quantity: float = Field(..., ge=0)
    unit: Optional[str] = None


class InventoryResponse(InventoryBase):
    id: int
    food_item_name: Optional[str] = None
    last_updated: datetime

    model_config = ConfigDict(from_attributes=True)

