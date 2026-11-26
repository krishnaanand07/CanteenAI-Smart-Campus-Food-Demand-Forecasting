from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.schemas.inventory import InventoryCreate, InventoryUpdate, InventoryResponse
from app.services.inventory_service import inventory_service
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.get("", response_model=List[InventoryResponse])
def get_inventory(db: Session = Depends(get_db)):
    """Retrieve all canteen inventory stock levels."""
    records = inventory_service.get_all(db)
    return [
        InventoryResponse(
            id=r.id,
            food_item_id=r.food_item_id,
            food_item_name=r.food_item.name if r.food_item else None,
            available_quantity=r.available_quantity,
            unit=r.unit,
            last_updated=r.last_updated,
        )
        for r in records
    ]


@router.post("", response_model=InventoryResponse, status_code=status.HTTP_201_CREATED)
def initialize_inventory(
    inv_in: InventoryCreate,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    """Set or initialize inventory level for a food item (Protected)."""
    r = inventory_service.update_inventory(
        db, inv_in.food_item_id, InventoryUpdate(available_quantity=inv_in.available_quantity, unit=inv_in.unit)
    )
    return InventoryResponse(
        id=r.id,
        food_item_id=r.food_item_id,
        food_item_name=r.food_item.name if r.food_item else None,
        available_quantity=r.available_quantity,
        unit=r.unit,
        last_updated=r.last_updated,
    )


@router.put("/{food_item_id}", response_model=InventoryResponse)
def update_inventory(
    food_item_id: int,
    inv_in: InventoryUpdate,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    """Adjust current inventory stock level for a food item (Protected)."""
    r = inventory_service.update_inventory(db, food_item_id, inv_in)
    return InventoryResponse(
        id=r.id,
        food_item_id=r.food_item_id,
        food_item_name=r.food_item.name if r.food_item else None,
        available_quantity=r.available_quantity,
        unit=r.unit,
        last_updated=r.last_updated,
    )

