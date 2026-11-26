from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy import Integer, String, Float, Boolean, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base


class FoodItem(Base):
    __tablename__ = "food_items"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    category: Mapped[str] = mapped_column(String(50), index=True, nullable=False)  # breakfast, lunch, snacks, beverages
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    unit_price: Mapped[float] = mapped_column(Float, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    sales: Mapped[List["SalesRecord"]] = relationship("SalesRecord", back_populates="food_item", cascade="all, delete-orphan")
    inventory: Mapped[Optional["InventoryItem"]] = relationship("InventoryItem", back_populates="food_item", uselist=False, cascade="all, delete-orphan")
    wastage_records: Mapped[List["WastageRecord"]] = relationship("WastageRecord", back_populates="food_item", cascade="all, delete-orphan")
    forecast_history: Mapped[List["ForecastHistory"]] = relationship("ForecastHistory", back_populates="food_item", cascade="all, delete-orphan")

