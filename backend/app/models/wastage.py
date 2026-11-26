from datetime import date, datetime, timezone
from typing import Optional
from sqlalchemy import Integer, Float, String, ForeignKey, Date, DateTime, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database.base import Base


class WastageRecord(Base):
    __tablename__ = "wastage_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    food_item_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("food_items.id", ondelete="CASCADE"), nullable=False, index=True
    )
    quantity_wasted: Mapped[float] = mapped_column(Float, nullable=False)
    wastage_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    wastage_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)  # 'recorded' or 'estimated'
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    # Relationships
    food_item: Mapped["FoodItem"] = relationship("FoodItem", back_populates="wastage_records")

