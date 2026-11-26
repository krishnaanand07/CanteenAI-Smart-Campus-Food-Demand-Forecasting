from typing import List
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.schemas.food_item import FoodItemCreate, FoodItemUpdate, FoodItemResponse
from app.services.food_item_service import food_item_service
from app.core.dependencies import get_current_user

router = APIRouter(prefix="/food-items", tags=["Food Items"])


@router.get("", response_model=List[FoodItemResponse])
def get_food_items(
    active_only: bool = Query(False, description="Filter active menu items only"),
    db: Session = Depends(get_db),
):
    """Retrieve all food items in the campus canteen menu catalog."""
    return food_item_service.get_all(db, active_only=active_only)


@router.get("/{id}", response_model=FoodItemResponse)
def get_food_item_by_id(id: int, db: Session = Depends(get_db)):
    """Retrieve a specific food item by its primary key ID."""
    return food_item_service.get_by_id(db, id)


@router.post("", response_model=FoodItemResponse, status_code=status.HTTP_201_CREATED)
def create_food_item(
    item_in: FoodItemCreate,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    """Add a new food item to the menu catalog (Protected)."""
    return food_item_service.create(db, item_in)


@router.put("/{id}", response_model=FoodItemResponse)
def update_food_item(
    id: int,
    item_in: FoodItemUpdate,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    """Update price, category, description or active status of a food item (Protected)."""
    return food_item_service.update(db, id, item_in)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_food_item(
    id: int,
    db: Session = Depends(get_db),
    _user=Depends(get_current_user),
):
    """Remove a food item from the catalog (Protected)."""
    food_item_service.delete(db, id)
    return None

