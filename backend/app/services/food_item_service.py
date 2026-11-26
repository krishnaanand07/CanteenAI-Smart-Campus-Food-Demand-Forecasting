from typing import List, Optional
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.food_item import FoodItem
from app.models.inventory import InventoryItem
from app.schemas.food_item import FoodItemCreate, FoodItemUpdate


class FoodItemService:
    @staticmethod
    def get_all(db: Session, active_only: bool = False) -> List[FoodItem]:
        query = db.query(FoodItem)
        if active_only:
            query = query.filter(FoodItem.is_active == True)
        return query.order_by(FoodItem.name.asc()).all()

    @staticmethod
    def get_by_id(db: Session, item_id: int) -> FoodItem:
        item = db.query(FoodItem).filter(FoodItem.id == item_id).first()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Food item with ID {item_id} not found.",
            )
        return item

    @staticmethod
    def create(db: Session, item_in: FoodItemCreate) -> FoodItem:
        # Check for duplicate name
        existing = db.query(FoodItem).filter(FoodItem.name.ilike(item_in.name.strip())).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Food item '{item_in.name}' already exists.",
            )

        new_item = FoodItem(
            name=item_in.name.strip(),
            category=item_in.category.strip().lower(),
            description=item_in.description,
            unit_price=item_in.unit_price,
            is_active=item_in.is_active,
        )
        db.add(new_item)
        db.commit()
        db.refresh(new_item)

        # Initialize corresponding zero-inventory entry if not exists
        inv = InventoryItem(
            food_item_id=new_item.id,
            available_quantity=0.0,
            unit="servings",
        )
        db.add(inv)
        db.commit()

        return new_item

    @staticmethod
    def update(db: Session, item_id: int, item_in: FoodItemUpdate) -> FoodItem:
        item = FoodItemService.get_by_id(db, item_id)

        update_data = item_in.model_dump(exclude_unset=True)
        if "name" in update_data and update_data["name"]:
            # Check for conflict with another item
            conflict = (
                db.query(FoodItem)
                .filter(FoodItem.name.ilike(update_data["name"].strip()), FoodItem.id != item_id)
                .first()
            )
            if conflict:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Another food item with name '{update_data['name']}' already exists.",
                )
            item.name = update_data["name"].strip()

        if "category" in update_data and update_data["category"]:
            item.category = update_data["category"].strip().lower()
        if "description" in update_data:
            item.description = update_data["description"]
        if "unit_price" in update_data and update_data["unit_price"] is not None:
            item.unit_price = update_data["unit_price"]
        if "is_active" in update_data and update_data["is_active"] is not None:
            item.is_active = update_data["is_active"]

        db.commit()
        db.refresh(item)
        return item

    @staticmethod
    def delete(db: Session, item_id: int) -> bool:
        item = FoodItemService.get_by_id(db, item_id)
        db.delete(item)
        db.commit()
        return True


food_item_service = FoodItemService()

