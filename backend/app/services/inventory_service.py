from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.food_item import FoodItem
from app.models.inventory import InventoryItem
from app.schemas.inventory import InventoryCreate, InventoryUpdate


class InventoryService:
    @staticmethod
    def get_all(db: Session) -> List[InventoryItem]:
        return db.query(InventoryItem).join(FoodItem).order_by(FoodItem.name.asc()).all()

    @staticmethod
    def get_by_food_item_id(db: Session, food_item_id: int) -> InventoryItem:
        inv = db.query(InventoryItem).filter(InventoryItem.food_item_id == food_item_id).first()
        if not inv:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Inventory for food item ID {food_item_id} not found.",
            )
        return inv

    @staticmethod
    def update_inventory(db: Session, food_item_id: int, inv_in: InventoryUpdate) -> InventoryItem:
        inv = db.query(InventoryItem).filter(InventoryItem.food_item_id == food_item_id).first()
        if not inv:
            # Check if food item exists
            item = db.query(FoodItem).filter(FoodItem.id == food_item_id).first()
            if not item:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Food item {food_item_id} does not exist.",
                )
            inv = InventoryItem(
                food_item_id=food_item_id,
                available_quantity=inv_in.available_quantity,
                unit=inv_in.unit or "servings",
            )
            db.add(inv)
        else:
            inv.available_quantity = inv_in.available_quantity
            if inv_in.unit:
                inv.unit = inv_in.unit

        db.commit()
        db.refresh(inv)
        return inv


inventory_service = InventoryService()

